# Warehouse Management System (WMS)

An ERP-inspired Warehouse Management System built using Flask and SQLite for inventory tracking, dispatch management, analytics, and automated document generation.

---

# Features

## Inventory Management
- Add and manage products
- SKU-based inventory tracking
- Shelf location management
- Real-time stock updates

## Inward & Outward Operations
- Record inward inventory
- Dispatch outward inventory
- Prevent negative stock dispatch

## Analytics Dashboard
- Total products
- Low stock alerts
- Old inventory tracking
- Total inventory quantity
- Dispatch analytics
- Most dispatched SKU

## Dispatch Management
Generate:
- Tax Invoice
- Delivery Challan
- RGP
- NRGP

with:
- Dynamic document numbers
- Dispatch history tracking
- PDF export support

## PDF Generation
Download:
- Invoice PDF
- Challan PDF
- RGP PDF
- NRGP PDF

---

# Tech Stack

- Python
- Flask
- SQLite
- HTML
- CSS
- ReportLab

---

# Project Structure

```bash
warehouse_management_system/
│
├── app.py
├── requirements.txt
├── Procfile
├── warehouse.db
│
├── templates/
│
└── README.md

Installation    
Clone Repository
git clone https://github.com/YOUR_USERNAME/warehouse-management-system.git

Move Into Project Folder
cd warehouse-management-system

Create Virtual Environment
python -m venv venv

Activate Virtual Environment
Windows
venv\Scripts\activate

Install Requirements
pip install -r requirements.txt

Run Application
python app.py


Future Improvements
Authentication & Role Management
Barcode Integration
PostgreSQL Integration
Cloud Deployment
Advanced Analytics
E-Way Bill API Integration

live demo link - https://warehousems.onrender.com
