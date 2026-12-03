# Solidev Books

GST-ready invoicing and accounting for Indian small businesses, on the web.

Made by Solidev Electrosoft, a small product studio in India: https://solidevelectrosoft.com

> This repository is a showcase. The product code is private. Here you will find what the product does,
> how it is built, how our team works, and one small open-source sample module.

## Live product

- Website (web app): https://solidevbooks.com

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

A Flutter mobile app is built alongside the web app, with dashboard, invoices, quotes, customers, products, expenses, bills, purchase orders and reports screens.

## Architecture

```mermaid
flowchart LR
    subgraph Clients
        WEB["Web app<br/>React + MUI<br/>(Azure Static Web Apps)"]
        MOB["Mobile app<br/>Flutter"]
    end

    subgraph API["REST API (Azure App Service)"]
        FLASK["Flask app<br/>JWT auth, roles and permissions,<br/>rate limiting, OpenAPI docs"]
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

| Layer | Technology | Version |
|---|---|---|
| Web | React | 19 |
| Web | Material UI (MUI) | 7 |
| Web | React Router | 7 |
| Web | TanStack Query | 5 |
| Web | Chart.js and Recharts | 4 / 3 |
| Web | Create React App (react-scripts) | 5.0.1 |
| Web hosting | Azure Static Web Apps, Node 20 build | - |
| Mobile | Flutter | 3.44.6 |
| Mobile | Riverpod (state) | 2.5 |
| Mobile | Dio (HTTP), go_router | 5.4 / 13.2 |
| Mobile | fl_chart, Syncfusion PDF viewer | 0.68 / 27.1 |
| API | Python | 3.12 |
| API | Flask | 3.1.0 |
| API | Flasgger (OpenAPI docs), Flask-Limiter | 0.9.7.1 / 3.5.0 |
| API | PyJWT | 2.8.0 |
| API | APScheduler | 3.10.4 |
| API | ReportLab (PDF) | 3.6+ |
| API | Gunicorn | 21.2.0 |
| Data | Azure Cosmos DB (azure-cosmos SDK) | 4.6.0 |
| Email | Azure Communication Services Email | 1.0.0 |
| Files | Azure Blob Storage | 12.25.1 |
| AI | Anthropic Claude API (bank statement parsing) | - |
| Tests | pytest (API), flutter_test + mocktail (mobile), Jest (web) | - |
| CI/CD | GitHub Actions | - |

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
