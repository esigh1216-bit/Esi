"""
Billing Confirmation Process with Identifier Management

This module provides a billing confirmation system with unique identifier generation,
validation, and tracking capabilities.
"""

import uuid
import json
from datetime import datetime
from typing import Dict, List, Optional
from enum import Enum


class ConfirmationStatus(Enum):
    """Status of a billing confirmation"""
    PENDING = "pending"
    CONFIRMED = "confirmed"
    CANCELLED = "cancelled"
    EXPIRED = "expired"


class BillingConfirmation:
    """Represents a billing confirmation with a unique identifier"""
    
    def __init__(self, amount: float, currency: str = "USD", metadata: Optional[Dict] = None):
        self.identifier = self._generate_identifier()
        self.amount = amount
        self.currency = currency
        self.status = ConfirmationStatus.PENDING
        self.created_at = datetime.now().isoformat()
        self.updated_at = self.created_at
        self.metadata = metadata or {}
    
    @staticmethod
    def _generate_identifier() -> str:
        """Generate a unique billing confirmation identifier"""
        return f"bc-{uuid.uuid4()}"
    
    @staticmethod
    def validate_identifier(identifier: str) -> bool:
        """Validate if a string is a valid billing confirmation identifier"""
        if not identifier.startswith("bc-"):
            return False
        
        try:
            # Extract UUID part and validate
            uuid_part = identifier[3:]
            uuid.UUID(uuid_part)
            return True
        except (ValueError, AttributeError):
            return False
    
    def confirm(self) -> None:
        """Confirm the billing"""
        if self.status == ConfirmationStatus.PENDING:
            self.status = ConfirmationStatus.CONFIRMED
            self.updated_at = datetime.now().isoformat()
    
    def cancel(self) -> None:
        """Cancel the billing confirmation"""
        if self.status == ConfirmationStatus.PENDING:
            self.status = ConfirmationStatus.CANCELLED
            self.updated_at = datetime.now().isoformat()
    
    def expire(self) -> None:
        """Mark the billing confirmation as expired"""
        if self.status == ConfirmationStatus.PENDING:
            self.status = ConfirmationStatus.EXPIRED
            self.updated_at = datetime.now().isoformat()
    
    def to_dict(self) -> Dict:
        """Convert to dictionary representation"""
        return {
            "identifier": self.identifier,
            "amount": self.amount,
            "currency": self.currency,
            "status": self.status.value,
            "created_at": self.created_at,
            "updated_at": self.updated_at,
            "metadata": self.metadata
        }
    
    def to_json(self) -> str:
        """Convert to JSON string"""
        return json.dumps(self.to_dict(), indent=2)
    
    @classmethod
    def from_dict(cls, data: Dict) -> 'BillingConfirmation':
        """Create instance from dictionary"""
        confirmation = cls(
            amount=data["amount"],
            currency=data.get("currency", "USD"),
            metadata=data.get("metadata", {})
        )
        confirmation.identifier = data["identifier"]
        confirmation.status = ConfirmationStatus(data["status"])
        confirmation.created_at = data["created_at"]
        confirmation.updated_at = data["updated_at"]
        return confirmation


class BillingConfirmationManager:
    """Manages multiple billing confirmations"""
    
    def __init__(self):
        self.confirmations: Dict[str, BillingConfirmation] = {}
    
    def create_confirmation(self, amount: float, currency: str = "USD", 
                          metadata: Optional[Dict] = None) -> BillingConfirmation:
        """Create a new billing confirmation"""
        confirmation = BillingConfirmation(amount, currency, metadata)
        self.confirmations[confirmation.identifier] = confirmation
        return confirmation
    
    def get_confirmation(self, identifier: str) -> Optional[BillingConfirmation]:
        """Retrieve a billing confirmation by identifier"""
        return self.confirmations.get(identifier)
    
    def confirm_billing(self, identifier: str) -> bool:
        """Confirm a billing by identifier"""
        confirmation = self.get_confirmation(identifier)
        if confirmation:
            confirmation.confirm()
            return True
        return False
    
    def cancel_billing(self, identifier: str) -> bool:
        """Cancel a billing by identifier"""
        confirmation = self.get_confirmation(identifier)
        if confirmation:
            confirmation.cancel()
            return True
        return False
    
    def list_confirmations(self, status: Optional[ConfirmationStatus] = None) -> List[BillingConfirmation]:
        """List all confirmations, optionally filtered by status"""
        confirmations = list(self.confirmations.values())
        if status:
            confirmations = [c for c in confirmations if c.status == status]
        return confirmations
    
    def save_to_file(self, filepath: str) -> None:
        """Save all confirmations to a JSON file"""
        data = {
            "confirmations": [c.to_dict() for c in self.confirmations.values()]
        }
        with open(filepath, 'w') as f:
            json.dump(data, f, indent=2)
    
    def load_from_file(self, filepath: str) -> None:
        """Load confirmations from a JSON file"""
        with open(filepath, 'r') as f:
            data = json.load(f)
        
        self.confirmations = {}
        for conf_data in data.get("confirmations", []):
            confirmation = BillingConfirmation.from_dict(conf_data)
            self.confirmations[confirmation.identifier] = confirmation


def main():
    """Example usage of the billing confirmation system"""
    # Create a manager
    manager = BillingConfirmationManager()
    
    # Create some billing confirmations
    bc1 = manager.create_confirmation(
        amount=99.99,
        currency="USD",
        metadata={"customer_id": "CUST001", "order_id": "ORD123"}
    )
    print(f"Created billing confirmation: {bc1.identifier}")
    print(bc1.to_json())
    
    # Validate an identifier
    test_id = "bc-eea6ddc7-5c12-4551-912b-365eee1b71d8"
    is_valid = BillingConfirmation.validate_identifier(test_id)
    print(f"\nIdentifier {test_id} is valid: {is_valid}")
    
    # Confirm a billing
    manager.confirm_billing(bc1.identifier)
    print(f"\nBilling confirmed: {bc1.identifier}")
    print(f"Status: {bc1.status.value}")
    
    # List all confirmations
    print(f"\nTotal confirmations: {len(manager.list_confirmations())}")
    print(f"Confirmed: {len(manager.list_confirmations(ConfirmationStatus.CONFIRMED))}")


if __name__ == "__main__":
    main()
