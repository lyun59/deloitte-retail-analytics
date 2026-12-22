# Telecom churn schema

A practice exercise: design a relational schema for a telecom customer-churn dataset in MySQL Workbench. The original model is `telecom_churn.mwb`, with its diagram below. `schema.sql` is the corrected version, and `check_schema.py` loads it into SQLite and checks that it accepts and rejects the right rows.

## The original model

![Original diagram](telecom_churn_schema.png)

The foreign keys point the wrong way:

- **Locations → Customers.** Each location row carries a `Customers_CustomerID`, and `ZipCode` is its primary key. A zip code can therefore belong to only one customer, so a second customer in the same zip code cannot be recorded. `Customers.ZipCode` already exists but references nothing.
- **Customers → Status and Customers → Services.** `Customers` holds `Status_CustomerID` and `Services_CustomerID` and references the other two tables. As drawn, one status or services row can be shared by many customers, and a customer cannot be inserted before its status and services exist. Both tables describe one customer each and are already keyed by `CustomerID`, so they should reference `Customers`, not the other way round. The two extra columns repeat the customer ID.

## The corrected model

```mermaid
erDiagram
    Locations ||--o{ Customers : "serves"
    Customers ||--o| Services : "subscribes to"
    Customers ||--o| Status : "rated in"
    Locations {
        VARCHAR ZipCode PK
        VARCHAR City
        VARCHAR State
    }
    Customers {
        INTEGER CustomerID PK
        VARCHAR ZipCode FK
        BOOLEAN Churn
        VARCHAR ChurnReason
    }
    Services {
        INTEGER CustomerID PK, FK
        VARCHAR InternetService
        VARCHAR ContractType
        DECIMAL MonthlyCharges
        BOOLEAN OnlineSecurity
    }
    Status {
        INTEGER CustomerID PK, FK
        SMALLINT SatisfactionScore
        SMALLINT DeviceSatisfaction
    }
```

Two constraints were added: a churn reason is allowed only for a customer who churned, and monthly charges cannot be negative.

## Checking it

```
$ python exercises/sql_schema/check_schema.py
ok   two customers can share a zip code
ok   a customer needs a known zip code
ok   services need a known customer
ok   status needs a known customer
ok   one services row per customer
ok   no churn reason without churn
ok   no negative charges
```

The same checks run in the test suite (`tests/test_exercises.py`).
