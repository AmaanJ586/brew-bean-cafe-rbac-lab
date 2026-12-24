# Brew & Bean Cafe – Access Control Lab (Task 1)

> **Lab Isolation & Synthetic Data Notice:** This portal runs strictly in an isolated local lab (`http://127.0.0.1:5000`, e.g., WSL2/Ubuntu or local Python) with no real network exposure. All branches, users, menu items, and orders are generated sample data—not real people.

## Overview
**Purpose:** Isolated Flask and SQLite staging lab for Brew & Bean Cafe (three branches, four roles) used as the baseline for role-based access control review, broken-access-control testing, hardening, and monitoring.

**Target:** Localhost-only (`127.0.0.1:5000`) with zero external or production targets.

## Repository Structure
- **app/app.py:** Flask portal handling login, logout, menu, orders, and staff views.
- **scripts/seed_cafe.py:** Seeds synthetic branches, users, menu items, and orders into `app/cafe_lab.db`.
- **rbac-permissions-map.md:** Matrix mapping roles to read, create, update, and delete operations.
- **access-control-decision.md:** Trade-off note on centralized route decorators vs. object-level checks.
- **requirements.txt:** Pinned Flask and Werkzeug dependencies.
- **.gitignore:** Keeps `__pycache__/`, `.env`, and the local `app/cafe_lab.db `out of Git.

## Setup & Run (Fresh Laptop)
- **Clone & enter:** 
  ```git clone [https://github.com/](https://github.com/)<your-username>/brew-bean-cafe-rbac-lab.git && cd brew-bean-cafe-rbac-lab
  ```
- **Virtual env:** 
  ```py -m venv .venv && source .venv\Scripts\activate)
  ```
- **Install:**
  ```py -m pip install -r requirements.txt
  ```
- **Seed:** 
  ```py scripts/seed_cafe.py
  ```
- **Start:** 
  ```py app/app.py
  ```

## Seeded Sample Accounts (Synthetic Only)
- **owner_demo / OwnerPass123!:** `owner` role, Downtown Roastery
- **mgr_downtown / ManagerPass123!:** `branch_manager` role, Downtown Roastery
- **barista_campus / BaristaPass123!:** `barista` role, Campus Kiosk
- **cust_alice / CustomerPass123!:** `customer` role, Riverside Café
- **cust_bob / CustomerPass123!:** `customer` role, Downtown Roastery

## Core Routes & Docs
- **Routes:** `/menu` (public sample menu), `/login` & `/logout` (sessions), `/orders` & `/orders/<id>` (orders), `/staff` (role-gated directory).
- **Docs:** See `rbac-permissions-map.md` and `access-control-decision.md`.


