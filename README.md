# Esi - Billing Confirmation Process

A robust billing confirmation system with unique identifier generation, validation, and tracking capabilities.

## Features

- **Unique Identifier Generation**: Automatically generates unique billing confirmation identifiers in the format `bc-{uuid}`
- **Identifier Validation**: Validates billing confirmation identifiers
- **Status Management**: Track confirmations through different states (PENDING, CONFIRMED, CANCELLED, EXPIRED)
- **Persistence**: Save and load confirmations to/from JSON files
- **Metadata Support**: Attach custom metadata to confirmations
- **Multi-currency Support**: Handle different currencies

## Installation

This project uses only Python standard library. No external dependencies required.

Requirements:
- Python 3.7+

```bash
git clone <repository-url>
cd esi
```

## Usage

### Basic Example

```python
from billing_confirmation import BillingConfirmationManager

# Create a manager
manager = BillingConfirmationManager()

# Create a billing confirmation
confirmation = manager.create_confirmation(
    amount=99.99,
    currency="USD",
    metadata={"customer_id": "CUST001", "order_id": "ORD123"}
)

print(f"Created: {confirmation.identifier}")

# Confirm the billing
manager.confirm_billing(confirmation.identifier)

# List all confirmations
all_confirmations = manager.list_confirmations()
```

### Identifier Validation

```python
from billing_confirmation import BillingConfirmation

# Validate an identifier
identifier = "bc-eea6ddc7-5c12-4551-912b-365eee1b71d8"
is_valid = BillingConfirmation.validate_identifier(identifier)
print(f"Valid: {is_valid}")
```

### Working with Status

```python
# Create and confirm
confirmation = manager.create_confirmation(amount=50.0)
confirmation.confirm()  # Status: CONFIRMED

# Create and cancel
confirmation2 = manager.create_confirmation(amount=75.0)
confirmation2.cancel()  # Status: CANCELLED

# Filter by status
from billing_confirmation import ConfirmationStatus

pending = manager.list_confirmations(ConfirmationStatus.PENDING)
confirmed = manager.list_confirmations(ConfirmationStatus.CONFIRMED)
```

### Persistence

```python
# Save to file
manager.save_to_file("confirmations.json")

# Load from file
new_manager = BillingConfirmationManager()
new_manager.load_from_file("confirmations.json")
```

## Running the Example

```bash
python billing_confirmation.py
```

## Running Tests

```bash
python -m unittest test_billing_confirmation.py
```

Or run with verbose output:

```bash
python -m unittest test_billing_confirmation.py -v
```

## API Reference

### BillingConfirmation

- `__init__(amount, currency="USD", metadata=None)`: Create a new billing confirmation
- `confirm()`: Mark as confirmed
- `cancel()`: Mark as cancelled
- `expire()`: Mark as expired
- `to_dict()`: Convert to dictionary
- `to_json()`: Convert to JSON string
- `validate_identifier(identifier)`: Static method to validate identifiers
- `from_dict(data)`: Class method to create from dictionary

### BillingConfirmationManager

- `create_confirmation(amount, currency="USD", metadata=None)`: Create new confirmation
- `get_confirmation(identifier)`: Retrieve by identifier
- `confirm_billing(identifier)`: Confirm a billing
- `cancel_billing(identifier)`: Cancel a billing
- `list_confirmations(status=None)`: List confirmations, optionally filtered by status
- `save_to_file(filepath)`: Save to JSON file
- `load_from_file(filepath)`: Load from JSON file

### ConfirmationStatus Enum

- `PENDING`: Initial state
- `CONFIRMED`: Successfully confirmed
- `CANCELLED`: Cancelled by user/system
- `EXPIRED`: Expired (timeout or other reason)

## Identifier Format

Billing confirmation identifiers follow the format: `bc-{uuid}`

Example: `bc-eea6ddc7-5c12-4551-912b-365eee1b71d8`

## License

MIT