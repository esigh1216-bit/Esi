"""
Unit tests for the Billing Confirmation Process
"""

import unittest
import json
import os
from billing_confirmation import (
    BillingConfirmation,
    BillingConfirmationManager,
    ConfirmationStatus
)


class TestBillingConfirmation(unittest.TestCase):
    """Test cases for BillingConfirmation class"""
    
    def test_identifier_generation(self):
        """Test that identifiers are generated correctly"""
        bc = BillingConfirmation(amount=100.0)
        self.assertTrue(bc.identifier.startswith("bc-"))
        self.assertEqual(len(bc.identifier), 39)  # bc- + 36 char UUID
    
    def test_identifier_validation(self):
        """Test identifier validation"""
        # Valid identifiers
        self.assertTrue(BillingConfirmation.validate_identifier(
            "bc-eea6ddc7-5c12-4551-912b-365eee1b71d8"
        ))
        self.assertTrue(BillingConfirmation.validate_identifier(
            "bc-12345678-1234-1234-1234-123456789abc"
        ))
        
        # Invalid identifiers
        self.assertFalse(BillingConfirmation.validate_identifier("invalid"))
        self.assertFalse(BillingConfirmation.validate_identifier("bc-invalid"))
        self.assertFalse(BillingConfirmation.validate_identifier("ac-eea6ddc7-5c12-4551-912b-365eee1b71d8"))
        self.assertFalse(BillingConfirmation.validate_identifier(""))
    
    def test_initial_status(self):
        """Test that initial status is PENDING"""
        bc = BillingConfirmation(amount=50.0)
        self.assertEqual(bc.status, ConfirmationStatus.PENDING)
    
    def test_confirm_billing(self):
        """Test confirming a billing"""
        bc = BillingConfirmation(amount=75.0)
        bc.confirm()
        self.assertEqual(bc.status, ConfirmationStatus.CONFIRMED)
    
    def test_cancel_billing(self):
        """Test cancelling a billing"""
        bc = BillingConfirmation(amount=25.0)
        bc.cancel()
        self.assertEqual(bc.status, ConfirmationStatus.CANCELLED)
    
    def test_expire_billing(self):
        """Test expiring a billing"""
        bc = BillingConfirmation(amount=150.0)
        bc.expire()
        self.assertEqual(bc.status, ConfirmationStatus.EXPIRED)
    
    def test_status_transitions(self):
        """Test that status only changes from PENDING"""
        bc = BillingConfirmation(amount=100.0)
        bc.confirm()
        self.assertEqual(bc.status, ConfirmationStatus.CONFIRMED)
        
        # Try to cancel after confirming - should not change
        bc.cancel()
        self.assertEqual(bc.status, ConfirmationStatus.CONFIRMED)
    
    def test_to_dict(self):
        """Test conversion to dictionary"""
        bc = BillingConfirmation(
            amount=99.99,
            currency="EUR",
            metadata={"test": "value"}
        )
        data = bc.to_dict()
        
        self.assertEqual(data["amount"], 99.99)
        self.assertEqual(data["currency"], "EUR")
        self.assertEqual(data["status"], "pending")
        self.assertEqual(data["metadata"]["test"], "value")
        self.assertIn("identifier", data)
        self.assertIn("created_at", data)
        self.assertIn("updated_at", data)
    
    def test_to_json(self):
        """Test JSON serialization"""
        bc = BillingConfirmation(amount=100.0)
        json_str = bc.to_json()
        data = json.loads(json_str)
        
        self.assertEqual(data["amount"], 100.0)
        self.assertEqual(data["currency"], "USD")
    
    def test_from_dict(self):
        """Test creation from dictionary"""
        original = BillingConfirmation(amount=200.0, currency="GBP")
        original.confirm()
        
        data = original.to_dict()
        restored = BillingConfirmation.from_dict(data)
        
        self.assertEqual(restored.identifier, original.identifier)
        self.assertEqual(restored.amount, original.amount)
        self.assertEqual(restored.currency, original.currency)
        self.assertEqual(restored.status, original.status)


class TestBillingConfirmationManager(unittest.TestCase):
    """Test cases for BillingConfirmationManager class"""
    
    def setUp(self):
        """Set up test fixtures"""
        self.manager = BillingConfirmationManager()
    
    def test_create_confirmation(self):
        """Test creating a confirmation"""
        bc = self.manager.create_confirmation(amount=100.0)
        self.assertIsNotNone(bc)
        self.assertEqual(bc.amount, 100.0)
        self.assertTrue(bc.identifier.startswith("bc-"))
    
    def test_get_confirmation(self):
        """Test retrieving a confirmation"""
        bc = self.manager.create_confirmation(amount=50.0)
        retrieved = self.manager.get_confirmation(bc.identifier)
        
        self.assertIsNotNone(retrieved)
        self.assertEqual(retrieved.identifier, bc.identifier)
        self.assertEqual(retrieved.amount, 50.0)
    
    def test_get_nonexistent_confirmation(self):
        """Test retrieving a non-existent confirmation"""
        result = self.manager.get_confirmation("bc-00000000-0000-0000-0000-000000000000")
        self.assertIsNone(result)
    
    def test_confirm_billing(self):
        """Test confirming a billing through manager"""
        bc = self.manager.create_confirmation(amount=75.0)
        success = self.manager.confirm_billing(bc.identifier)
        
        self.assertTrue(success)
        self.assertEqual(bc.status, ConfirmationStatus.CONFIRMED)
    
    def test_confirm_nonexistent_billing(self):
        """Test confirming a non-existent billing"""
        success = self.manager.confirm_billing("bc-00000000-0000-0000-0000-000000000000")
        self.assertFalse(success)
    
    def test_cancel_billing(self):
        """Test cancelling a billing through manager"""
        bc = self.manager.create_confirmation(amount=25.0)
        success = self.manager.cancel_billing(bc.identifier)
        
        self.assertTrue(success)
        self.assertEqual(bc.status, ConfirmationStatus.CANCELLED)
    
    def test_list_confirmations(self):
        """Test listing all confirmations"""
        bc1 = self.manager.create_confirmation(amount=100.0)
        bc2 = self.manager.create_confirmation(amount=200.0)
        bc3 = self.manager.create_confirmation(amount=300.0)
        
        all_confirmations = self.manager.list_confirmations()
        self.assertEqual(len(all_confirmations), 3)
    
    def test_list_confirmations_by_status(self):
        """Test listing confirmations filtered by status"""
        bc1 = self.manager.create_confirmation(amount=100.0)
        bc2 = self.manager.create_confirmation(amount=200.0)
        bc3 = self.manager.create_confirmation(amount=300.0)
        
        self.manager.confirm_billing(bc1.identifier)
        self.manager.cancel_billing(bc2.identifier)
        
        pending = self.manager.list_confirmations(ConfirmationStatus.PENDING)
        confirmed = self.manager.list_confirmations(ConfirmationStatus.CONFIRMED)
        cancelled = self.manager.list_confirmations(ConfirmationStatus.CANCELLED)
        
        self.assertEqual(len(pending), 1)
        self.assertEqual(len(confirmed), 1)
        self.assertEqual(len(cancelled), 1)
    
    def test_save_and_load(self):
        """Test saving and loading confirmations"""
        # Create some confirmations
        bc1 = self.manager.create_confirmation(amount=100.0, metadata={"order": "123"})
        bc2 = self.manager.create_confirmation(amount=200.0, currency="EUR")
        self.manager.confirm_billing(bc1.identifier)
        
        # Save to file
        test_file = "test_confirmations.json"
        self.manager.save_to_file(test_file)
        
        # Create new manager and load
        new_manager = BillingConfirmationManager()
        new_manager.load_from_file(test_file)
        
        # Verify
        self.assertEqual(len(new_manager.list_confirmations()), 2)
        
        loaded_bc1 = new_manager.get_confirmation(bc1.identifier)
        self.assertIsNotNone(loaded_bc1)
        self.assertEqual(loaded_bc1.amount, 100.0)
        self.assertEqual(loaded_bc1.status, ConfirmationStatus.CONFIRMED)
        self.assertEqual(loaded_bc1.metadata["order"], "123")
        
        # Clean up
        os.remove(test_file)


if __name__ == "__main__":
    unittest.main()
