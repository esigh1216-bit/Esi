#!/usr/bin/env python3
"""
Tests for the Billing Confirmation Process System
"""

import unittest
import uuid
from datetime import datetime
from billing_confirmation import (
    BillingConfirmationProcessor,
    BillingConfirmation,
    ConfirmationStatus
)


class TestBillingConfirmationProcessor(unittest.TestCase):
    """Test cases for BillingConfirmationProcessor."""
    
    def setUp(self):
        """Set up test fixtures."""
        self.processor = BillingConfirmationProcessor()
        self.valid_identifier = "bc-eea6ddc7-5c12-4551-912b-365eee1b71d8"
        self.invalid_identifiers = [
            "invalid-identifier",
            "bc-invalid-uuid",
            "eea6ddc7-5c12-4551-912b-365eee1b71d8",  # missing prefix
            "bc-eea6ddc7-5c12-4551-912b",  # incomplete UUID
            "BC-eea6ddc7-5c12-4551-912b-365eee1b71d8",  # wrong case prefix
            "",
            None,
            123
        ]
    
    def test_is_valid_identifier_with_valid_input(self):
        """Test identifier validation with valid input."""
        self.assertTrue(self.processor.is_valid_identifier(self.valid_identifier))
        
        # Test that it works with lowercase (which is the expected format)
        self.assertTrue(self.processor.is_valid_identifier(self.valid_identifier.lower()))
    
    def test_is_valid_identifier_with_invalid_input(self):
        """Test identifier validation with invalid input."""
        for invalid_id in self.invalid_identifiers:
            with self.subTest(invalid_id=invalid_id):
                self.assertFalse(self.processor.is_valid_identifier(invalid_id))
    
    def test_extract_uuid_with_valid_identifier(self):
        """Test UUID extraction with valid identifier."""
        expected_uuid = "eea6ddc7-5c12-4551-912b-365eee1b71d8"
        extracted_uuid = self.processor.extract_uuid(self.valid_identifier)
        self.assertEqual(extracted_uuid, expected_uuid)
    
    def test_extract_uuid_with_invalid_identifier(self):
        """Test UUID extraction with invalid identifier."""
        for invalid_id in self.invalid_identifiers:
            with self.subTest(invalid_id=invalid_id):
                self.assertIsNone(self.processor.extract_uuid(invalid_id))
    
    def test_generate_identifier(self):
        """Test identifier generation."""
        identifier = self.processor.generate_identifier()
        
        # Check format
        self.assertTrue(identifier.startswith("bc-"))
        self.assertTrue(self.processor.is_valid_identifier(identifier))
        
        # Check uniqueness
        identifier2 = self.processor.generate_identifier()
        self.assertNotEqual(identifier, identifier2)
    
    def test_process_identifier_new(self):
        """Test processing a new identifier."""
        metadata = {"source": "test", "amount": 100.00}
        confirmation = self.processor.process_identifier(self.valid_identifier, metadata)
        
        self.assertIsInstance(confirmation, BillingConfirmation)
        self.assertEqual(confirmation.identifier, self.valid_identifier)
        self.assertEqual(confirmation.uuid_part, "eea6ddc7-5c12-4551-912b-365eee1b71d8")
        self.assertEqual(confirmation.status, ConfirmationStatus.PENDING)
        self.assertEqual(confirmation.metadata, metadata)
        self.assertIsInstance(confirmation.created_at, datetime)
        self.assertIsInstance(confirmation.updated_at, datetime)
    
    def test_process_identifier_existing(self):
        """Test processing an existing identifier."""
        # First processing
        metadata1 = {"source": "test1"}
        confirmation1 = self.processor.process_identifier(self.valid_identifier, metadata1)
        original_created_at = confirmation1.created_at
        
        # Second processing with additional metadata
        metadata2 = {"source": "test2", "updated": True}
        confirmation2 = self.processor.process_identifier(self.valid_identifier, metadata2)
        
        # Should be the same object
        self.assertIs(confirmation1, confirmation2)
        
        # Created time should remain the same, updated time should change
        self.assertEqual(confirmation2.created_at, original_created_at)
        self.assertGreater(confirmation2.updated_at, original_created_at)
        
        # Metadata should be merged
        expected_metadata = {"source": "test2", "updated": True}
        self.assertEqual(confirmation2.metadata, expected_metadata)
    
    def test_process_identifier_invalid(self):
        """Test processing an invalid identifier."""
        with self.assertRaises(ValueError) as context:
            self.processor.process_identifier("invalid-identifier")
        
        self.assertIn("Invalid billing confirmation identifier", str(context.exception))
    
    def test_update_status_existing(self):
        """Test updating status of existing confirmation."""
        # Create confirmation first
        self.processor.process_identifier(self.valid_identifier)
        
        # Update status
        result = self.processor.update_status(self.valid_identifier, ConfirmationStatus.CONFIRMED)
        self.assertTrue(result)
        
        # Verify status was updated
        confirmation = self.processor.get_confirmation(self.valid_identifier)
        self.assertEqual(confirmation.status, ConfirmationStatus.CONFIRMED)
    
    def test_update_status_nonexistent(self):
        """Test updating status of non-existent confirmation."""
        result = self.processor.update_status("bc-00000000-0000-0000-0000-000000000000", ConfirmationStatus.CONFIRMED)
        self.assertFalse(result)
    
    def test_get_confirmation_existing(self):
        """Test getting existing confirmation."""
        # Create confirmation first
        original = self.processor.process_identifier(self.valid_identifier)
        
        # Retrieve confirmation
        retrieved = self.processor.get_confirmation(self.valid_identifier)
        self.assertIs(original, retrieved)
    
    def test_get_confirmation_nonexistent(self):
        """Test getting non-existent confirmation."""
        confirmation = self.processor.get_confirmation("bc-00000000-0000-0000-0000-000000000000")
        self.assertIsNone(confirmation)
    
    def test_list_confirmations_all(self):
        """Test listing all confirmations."""
        # Create multiple confirmations
        id1 = self.processor.generate_identifier()
        id2 = self.processor.generate_identifier()
        
        self.processor.process_identifier(id1)
        self.processor.process_identifier(id2)
        self.processor.update_status(id1, ConfirmationStatus.CONFIRMED)
        
        # List all confirmations
        all_confirmations = self.processor.list_confirmations()
        self.assertEqual(len(all_confirmations), 2)
    
    def test_list_confirmations_filtered(self):
        """Test listing confirmations filtered by status."""
        # Create multiple confirmations with different statuses
        id1 = self.processor.generate_identifier()
        id2 = self.processor.generate_identifier()
        id3 = self.processor.generate_identifier()
        
        self.processor.process_identifier(id1)  # PENDING
        self.processor.process_identifier(id2)  # PENDING -> CONFIRMED
        self.processor.process_identifier(id3)  # PENDING -> FAILED
        
        self.processor.update_status(id2, ConfirmationStatus.CONFIRMED)
        self.processor.update_status(id3, ConfirmationStatus.FAILED)
        
        # Test filtering
        pending = self.processor.list_confirmations(ConfirmationStatus.PENDING)
        confirmed = self.processor.list_confirmations(ConfirmationStatus.CONFIRMED)
        failed = self.processor.list_confirmations(ConfirmationStatus.FAILED)
        
        self.assertEqual(len(pending), 1)
        self.assertEqual(len(confirmed), 1)
        self.assertEqual(len(failed), 1)
        
        self.assertEqual(pending[0].identifier, id1)
        self.assertEqual(confirmed[0].identifier, id2)
        self.assertEqual(failed[0].identifier, id3)


class TestBillingConfirmation(unittest.TestCase):
    """Test cases for BillingConfirmation dataclass."""
    
    def test_billing_confirmation_creation(self):
        """Test BillingConfirmation creation with default values."""
        identifier = "bc-eea6ddc7-5c12-4551-912b-365eee1b71d8"
        uuid_part = "eea6ddc7-5c12-4551-912b-365eee1b71d8"
        
        confirmation = BillingConfirmation(identifier=identifier, uuid_part=uuid_part)
        
        self.assertEqual(confirmation.identifier, identifier)
        self.assertEqual(confirmation.uuid_part, uuid_part)
        self.assertEqual(confirmation.status, ConfirmationStatus.PENDING)
        self.assertIsInstance(confirmation.created_at, datetime)
        self.assertIsInstance(confirmation.updated_at, datetime)
        self.assertEqual(confirmation.metadata, {})
    
    def test_billing_confirmation_with_custom_values(self):
        """Test BillingConfirmation creation with custom values."""
        identifier = "bc-eea6ddc7-5c12-4551-912b-365eee1b71d8"
        uuid_part = "eea6ddc7-5c12-4551-912b-365eee1b71d8"
        status = ConfirmationStatus.CONFIRMED
        metadata = {"amount": 250.00, "currency": "USD"}
        created_at = datetime(2023, 1, 1, 12, 0, 0)
        updated_at = datetime(2023, 1, 1, 12, 30, 0)
        
        confirmation = BillingConfirmation(
            identifier=identifier,
            uuid_part=uuid_part,
            status=status,
            created_at=created_at,
            updated_at=updated_at,
            metadata=metadata
        )
        
        self.assertEqual(confirmation.identifier, identifier)
        self.assertEqual(confirmation.uuid_part, uuid_part)
        self.assertEqual(confirmation.status, status)
        self.assertEqual(confirmation.created_at, created_at)
        self.assertEqual(confirmation.updated_at, updated_at)
        self.assertEqual(confirmation.metadata, metadata)


class TestConfirmationStatus(unittest.TestCase):
    """Test cases for ConfirmationStatus enum."""
    
    def test_confirmation_status_values(self):
        """Test ConfirmationStatus enum values."""
        self.assertEqual(ConfirmationStatus.PENDING.value, "pending")
        self.assertEqual(ConfirmationStatus.PROCESSING.value, "processing")
        self.assertEqual(ConfirmationStatus.CONFIRMED.value, "confirmed")
        self.assertEqual(ConfirmationStatus.FAILED.value, "failed")
        self.assertEqual(ConfirmationStatus.CANCELLED.value, "cancelled")


class TestIntegration(unittest.TestCase):
    """Integration tests for the complete billing confirmation workflow."""
    
    def test_complete_workflow(self):
        """Test a complete billing confirmation workflow."""
        processor = BillingConfirmationProcessor()
        identifier = "bc-eea6ddc7-5c12-4551-912b-365eee1b71d8"
        
        # Step 1: Process initial identifier
        confirmation = processor.process_identifier(identifier, {
            "amount": 150.00,
            "currency": "USD",
            "customer_id": "cust_123"
        })
        
        self.assertEqual(confirmation.status, ConfirmationStatus.PENDING)
        
        # Step 2: Start processing
        processor.update_status(identifier, ConfirmationStatus.PROCESSING)
        self.assertEqual(confirmation.status, ConfirmationStatus.PROCESSING)
        
        # Step 3: Add more metadata during processing
        processor.process_identifier(identifier, {
            "processed_by": "system",
            "processing_time": "2023-01-01T12:00:00Z"
        })
        
        expected_metadata = {
            "amount": 150.00,
            "currency": "USD",
            "customer_id": "cust_123",
            "processed_by": "system",
            "processing_time": "2023-01-01T12:00:00Z"
        }
        self.assertEqual(confirmation.metadata, expected_metadata)
        
        # Step 4: Confirm the billing
        processor.update_status(identifier, ConfirmationStatus.CONFIRMED)
        self.assertEqual(confirmation.status, ConfirmationStatus.CONFIRMED)
        
        # Step 5: Verify final state
        final_confirmation = processor.get_confirmation(identifier)
        self.assertIs(final_confirmation, confirmation)
        self.assertEqual(final_confirmation.status, ConfirmationStatus.CONFIRMED)
        
        # Step 6: Verify it appears in filtered lists
        confirmed_list = processor.list_confirmations(ConfirmationStatus.CONFIRMED)
        self.assertEqual(len(confirmed_list), 1)
        self.assertIs(confirmed_list[0], confirmation)


if __name__ == "__main__":
    # Run the specific identifier test first
    print("=" * 60)
    print("TESTING THE PROVIDED IDENTIFIER")
    print("=" * 60)
    
    processor = BillingConfirmationProcessor()
    test_identifier = "bc-eea6ddc7-5c12-4551-912b-365eee1b71d8"
    
    print(f"Identifier: {test_identifier}")
    print(f"Is valid: {processor.is_valid_identifier(test_identifier)}")
    
    if processor.is_valid_identifier(test_identifier):
        uuid_part = processor.extract_uuid(test_identifier)
        print(f"UUID part: {uuid_part}")
        
        confirmation = processor.process_identifier(test_identifier, {
            "test_run": True,
            "timestamp": datetime.now().isoformat()
        })
        
        print(f"Confirmation created: {confirmation}")
        print(f"Status: {confirmation.status.value}")
    
    print("\n" + "=" * 60)
    print("RUNNING UNIT TESTS")
    print("=" * 60)
    
    # Run all unit tests
    unittest.main(verbosity=2)