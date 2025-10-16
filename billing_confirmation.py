#!/usr/bin/env python3
"""
Billing Confirmation Process System

This module handles billing confirmation process identifiers and their associated operations.
"""

import uuid
import re
from datetime import datetime
from typing import Optional, Dict, Any
from dataclasses import dataclass, field
from enum import Enum


class ConfirmationStatus(Enum):
    """Status of a billing confirmation process."""
    PENDING = "pending"
    PROCESSING = "processing"
    CONFIRMED = "confirmed"
    FAILED = "failed"
    CANCELLED = "cancelled"


@dataclass
class BillingConfirmation:
    """Represents a billing confirmation process."""
    identifier: str
    uuid_part: str
    status: ConfirmationStatus = ConfirmationStatus.PENDING
    created_at: datetime = field(default_factory=datetime.now)
    updated_at: datetime = field(default_factory=datetime.now)
    metadata: Dict[str, Any] = field(default_factory=dict)


class BillingConfirmationProcessor:
    """Processes billing confirmation identifiers and manages their lifecycle."""
    
    PREFIX = "bc-"
    IDENTIFIER_PATTERN = re.compile(r'^bc-([0-9a-f]{8}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{12})$')
    
    def __init__(self):
        self.confirmations: Dict[str, BillingConfirmation] = {}
    
    @classmethod
    def is_valid_identifier(cls, identifier: str) -> bool:
        """
        Validate if the given identifier is a valid billing confirmation identifier.
        
        Args:
            identifier: The identifier to validate
            
        Returns:
            True if valid, False otherwise
        """
        if not isinstance(identifier, str):
            return False
        
        return bool(cls.IDENTIFIER_PATTERN.match(identifier))
    
    @classmethod
    def extract_uuid(cls, identifier: str) -> Optional[str]:
        """
        Extract the UUID part from a billing confirmation identifier.
        
        Args:
            identifier: The billing confirmation identifier
            
        Returns:
            The UUID part if valid, None otherwise
        """
        if not isinstance(identifier, str):
            return None
        
        match = cls.IDENTIFIER_PATTERN.match(identifier)
        return match.group(1) if match else None
    
    @classmethod
    def generate_identifier(cls) -> str:
        """
        Generate a new billing confirmation identifier.
        
        Returns:
            A new billing confirmation identifier
        """
        return f"{cls.PREFIX}{uuid.uuid4()}"
    
    def process_identifier(self, identifier: str, metadata: Optional[Dict[str, Any]] = None) -> BillingConfirmation:
        """
        Process a billing confirmation identifier.
        
        Args:
            identifier: The billing confirmation identifier to process
            metadata: Optional metadata associated with the confirmation
            
        Returns:
            The BillingConfirmation object
            
        Raises:
            ValueError: If the identifier is invalid
        """
        if not self.is_valid_identifier(identifier):
            raise ValueError(f"Invalid billing confirmation identifier: {identifier}")
        
        uuid_part = self.extract_uuid(identifier)
        
        if identifier in self.confirmations:
            # Update existing confirmation
            confirmation = self.confirmations[identifier]
            confirmation.updated_at = datetime.now()
            if metadata:
                confirmation.metadata.update(metadata)
        else:
            # Create new confirmation
            confirmation = BillingConfirmation(
                identifier=identifier,
                uuid_part=uuid_part,
                metadata=metadata or {}
            )
            self.confirmations[identifier] = confirmation
        
        return confirmation
    
    def update_status(self, identifier: str, status: ConfirmationStatus) -> bool:
        """
        Update the status of a billing confirmation.
        
        Args:
            identifier: The billing confirmation identifier
            status: The new status
            
        Returns:
            True if updated successfully, False if identifier not found
        """
        if identifier in self.confirmations:
            self.confirmations[identifier].status = status
            self.confirmations[identifier].updated_at = datetime.now()
            return True
        return False
    
    def get_confirmation(self, identifier: str) -> Optional[BillingConfirmation]:
        """
        Get a billing confirmation by identifier.
        
        Args:
            identifier: The billing confirmation identifier
            
        Returns:
            The BillingConfirmation object if found, None otherwise
        """
        return self.confirmations.get(identifier)
    
    def list_confirmations(self, status: Optional[ConfirmationStatus] = None) -> list[BillingConfirmation]:
        """
        List all confirmations, optionally filtered by status.
        
        Args:
            status: Optional status filter
            
        Returns:
            List of BillingConfirmation objects
        """
        confirmations = list(self.confirmations.values())
        if status:
            confirmations = [c for c in confirmations if c.status == status]
        return confirmations


def main():
    """Main function to demonstrate the billing confirmation system."""
    processor = BillingConfirmationProcessor()
    
    # Process the provided identifier
    identifier = "bc-eea6ddc7-5c12-4551-912b-365eee1b71d8"
    
    print(f"Processing identifier: {identifier}")
    print(f"Is valid: {processor.is_valid_identifier(identifier)}")
    
    if processor.is_valid_identifier(identifier):
        uuid_part = processor.extract_uuid(identifier)
        print(f"UUID part: {uuid_part}")
        
        # Process the identifier
        confirmation = processor.process_identifier(identifier, {
            "source": "manual_entry",
            "processed_at": datetime.now().isoformat()
        })
        
        print(f"Created confirmation: {confirmation}")
        
        # Update status to processing
        processor.update_status(identifier, ConfirmationStatus.PROCESSING)
        print(f"Updated status to: {confirmation.status}")
        
        # Simulate confirmation
        processor.update_status(identifier, ConfirmationStatus.CONFIRMED)
        print(f"Final status: {confirmation.status}")
        
        # Display final confirmation details
        final_confirmation = processor.get_confirmation(identifier)
        print(f"\nFinal confirmation details:")
        print(f"  Identifier: {final_confirmation.identifier}")
        print(f"  UUID: {final_confirmation.uuid_part}")
        print(f"  Status: {final_confirmation.status.value}")
        print(f"  Created: {final_confirmation.created_at}")
        print(f"  Updated: {final_confirmation.updated_at}")
        print(f"  Metadata: {final_confirmation.metadata}")


if __name__ == "__main__":
    main()