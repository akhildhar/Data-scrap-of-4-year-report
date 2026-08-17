# Zenoti Sales-Accrual Batch Exporter

Automates extraction of historical Sales-Accrual reports from Zenoti:

- Logs in (including machine authentication handling)
- Navigates to the Sales-Accrual report
- Applies filters (Centers, Item Type = Package, Invoice Status = Open, Sale Type)
- Exports data for multiple predefined date ranges (2022–present)
- Downloads Excel files and combines Package + Service sheets into a single final workbook
- Creates an additional mapped “Sales-Accrual Package till Date” sheet with standardized columns
