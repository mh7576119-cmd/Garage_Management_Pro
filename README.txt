GARAGE MANAGEMENT PRO

Run:
  python garage_management_pro.py

Requirements:
  Python 3.10+ (Tkinter and SQLite are included with standard Python installations).

Database:
  garage_management_pro.db is created automatically beside the Python file.

Recommended data-entry order:
  1. Customers
  2. Mechanics / Staff
  3. Service Types
  4. Vehicles
  5. Spare Parts Inventory
  6. Service Job Cards
  7. Parts Consumption
  8. GST Invoices
  9. Payment Collection
  10. Expenses

Connected dropdowns:
  - Vehicles -> Customers
  - Job Cards -> Customers, Vehicles, Mechanics, Service Types
  - Parts Consumption -> Job Cards, Spare Parts
  - GST Invoices -> Job Cards, Customers, Vehicles
  - Payment Collection -> Invoices, Customers

GST:
  Invoice GST amount and grand total are calculated automatically:
  (Labour + Parts - Discount) + GST.
  GST rate is a single rate field. Split CGST/SGST or IGST presentation,
  business GSTIN configuration, invoice printing/PDF, and tax filing reports
  are not included in this starter version.

Inventory:
  Saving a Parts Consumption entry deducts stock. Deleting the entry restores stock.
  Always back up the database before major changes.

This is a desktop starter application. Validate tax settings and invoice formats
with your accountant before using it for statutory GST invoicing.
