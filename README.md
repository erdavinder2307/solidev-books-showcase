<p align="center">
  <img src="docs/media/banner.jpg" alt="Solidev Books: GST-ready invoicing and accounting for Indian small businesses" width="100%">
</p>

# Solidev Books

<p>
  <a href="https://solidevbooks.com"><img alt="Live web app" src="https://img.shields.io/badge/Web_app-solidevbooks.com-2563EB"></a>
  <a href="https://demo.solidevbooks.com"><img alt="Try the demo" src="https://img.shields.io/badge/Demo-no_signup-10B981"></a>
  <img alt="React" src="https://img.shields.io/badge/React-20232A?logo=react&logoColor=white">
  <img alt="Python" src="https://img.shields.io/badge/Python-3776AB?logo=python&logoColor=white">
  <img alt="Azure" src="https://img.shields.io/badge/Azure-0078D4?logo=microsoftazure&logoColor=white">
</p>

GST-ready invoicing and accounting for Indian small businesses, on the web.

Made by Solidev Electrosoft, a small product studio in India: https://solidevelectrosoft.com

> This repository is a showcase. The product code is private. Here you will find what the product does,
> how it is built, how our team works, and one small open-source sample module.

## Live product

- Website (web app): https://solidevbooks.com

## Screenshots

Screenshots from the public demo workspace, which uses a made-up sample company: https://demo.solidevbooks.com

<p align="center">
  <img src="docs/media/screen-1.jpg" alt="Dashboard: Revenue, payments, expenses and overdue alerts" width="100%"><br>
  <b>Dashboard</b>: Revenue, payments, expenses and overdue alerts
</p>

<table>
  <tr>
    <td align="center" width="50%"><img src="docs/media/screen-2.jpg" alt="Invoices: Status filters, balances due and quick actions"><br><b>Invoices</b>: Status filters, balances due and quick actions</td>
    <td align="center" width="50%"><img src="docs/media/screen-3.jpg" alt="Reports: Profit and loss with charts, ready to export"><br><b>Reports</b>: Profit and loss with charts, ready to export</td>
  </tr>
</table>

## What it does

Based on the product source, November 2026:

- **GST invoices** with CGST/SGST or IGST, a check for the fields GST Rule 46 asks for, PDF download and emailing the invoice to the customer.
- **Quotes and sales orders**, with one-click conversion of a quote.
- **Recurring invoice profiles**, generated on schedule by a background job.
- **Payment reminders** for overdue invoices, by email and in-app notification.
- **Customers, products and stock**: item catalogue and stock adjustments.
- **Purchases**: vendors, purchase orders, bills and expenses.
- **Banking**: bank accounts, statement import (Excel or PDF, including password-protected files) with AI-assisted parsing, and reconciliation with match suggestions.
- **Reports**: profit and loss, balance sheet, cash flow, receivables and payables ageing, sales summary, GST tax summary and GSTR-1 data.
- **Customer portal**: a link where a customer can view their invoice.
- **Teams and control**: users, roles and permissions, approvals and an audit log.

A Flutter mobile app, not yet released in any store, is built alongside the web app, with dashboard, invoices, quotes, customers, products, expenses, bills, purchase orders and reports screens.

## Architecture

```mermaid
flowchart LR
    subgraph Clients
        WEB["Web app<br/>React + MUI<br/>(Azure Static Web Apps)"]
        MOB["Mobile app<br/>Flutter<br/>(not yet released)"]
    end

    subgraph API["REST API (Azure App Service)"]
        FLASK["Flask app<br/>JWT auth, roles and permissions,<br/>rate limiting"]
        JOBS["Background jobs<br/>recurring invoices, reminders"]
        PDF["PDF invoices<br/>(ReportLab)"]
    end

    DB[("Azure Cosmos DB<br/>multi-tenant documents")]
    MAIL["Azure Communication Services<br/>Email"]
    BLOB["Azure Blob Storage<br/>uploaded statements"]
    AI["AI model API<br/>bank statement parsing"]
    CI["GitHub Actions<br/>build and deploy"]

    WEB -- "HTTPS + JWT" --> FLASK
    MOB -- "HTTPS + JWT" --> FLASK
    FLASK --> DB
    JOBS --> DB
    FLASK --> PDF
    FLASK --> MAIL
    JOBS --> MAIL
    FLASK --> BLOB
    FLASK --> AI
    CI -.-> WEB
    CI -.-> API
```

## Tech stack

| Layer | Technology |
|---|---|
| Web | React, Material UI (MUI), React Router, TanStack Query |
| Web | Chart.js and Recharts |
| Web | Create React App |
| Web hosting | Azure Static Web Apps |
| Mobile (not yet released) | Flutter, Riverpod, Dio, go_router, fl_chart, Syncfusion PDF viewer |
| API | Python, Flask, Flask-Limiter |
| API | PyJWT, APScheduler |
| API | ReportLab (PDF), Gunicorn |
| Data | Azure Cosmos DB |
| Email | Azure Communication Services Email |
| Files | Azure Blob Storage |
| AI | Anthropic Claude API (bank statement parsing) |
| Tests | pytest (API), flutter_test + mocktail (mobile), Jest (web) |
| CI/CD | GitHub Actions |

## How we build

Solidev Books is built by Solidev Electrosoft with an AI-assisted team. Each team member is an AI with one role:

- **Asha**, AI project manager
- **Arjun**, AI developer: picks up a ticket and opens a draft pull request
- **Kabir**, AI pull request reviewer
- **Meera**, AI tester
- **Naina**, AI growth lead

A person, Davinder, approves and merges every change. Nothing reaches production without that approval.

Team activity: https://github.com/erdavinder2307/ai-team-stats

## Sample module

[`sample/`](sample/) holds one small, self-contained module: a GST split helper
(CGST + SGST/UTGST or IGST by place of supply, rounded to the paisa with `Decimal`) and its pytest tests.
It is written fresh for this showcase from the public GST rules. It is not product code.

```bash
python -m pip install pytest
python -m pytest sample -q
```

## License

The code in `sample/` is released under the [MIT License](LICENSE).
Solidev Books itself, its name, design and source code, is proprietary to Solidev Electrosoft and is not covered by this license.
