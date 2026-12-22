-- Telecom churn: corrected schema.
-- Runs on MySQL 8.0.16+ (which enforces CHECK constraints) and on SQLite (with PRAGMA foreign_keys = ON).
--
-- Changes from the original model (telecom_churn.mwb):
--   * Locations no longer points at a customer. Each customer points at a location, so a
--     zip code can serve many customers.
--   * Status and Services are one row per customer, keyed by CustomerID and referencing
--     Customers. The extra Status_CustomerID and Services_CustomerID columns are gone.
--   * A churn reason is allowed only for customers who churned.

CREATE TABLE Locations (
    ZipCode VARCHAR(10) NOT NULL,
    City    VARCHAR(50) NOT NULL,
    State   VARCHAR(50) NOT NULL,
    PRIMARY KEY (ZipCode)
);

CREATE TABLE Customers (
    CustomerID  INTEGER      NOT NULL,
    ZipCode     VARCHAR(10)  NOT NULL,
    Churn       BOOLEAN      NOT NULL DEFAULT FALSE,
    ChurnReason VARCHAR(255),
    PRIMARY KEY (CustomerID),
    FOREIGN KEY (ZipCode) REFERENCES Locations (ZipCode),
    CHECK (Churn OR ChurnReason IS NULL)
);

CREATE TABLE Services (
    CustomerID      INTEGER       NOT NULL,
    InternetService VARCHAR(50),
    ContractType    VARCHAR(50)   NOT NULL,
    MonthlyCharges  DECIMAL(10, 2) NOT NULL,
    OnlineSecurity  BOOLEAN       NOT NULL DEFAULT FALSE,
    PRIMARY KEY (CustomerID),
    FOREIGN KEY (CustomerID) REFERENCES Customers (CustomerID),
    CHECK (MonthlyCharges >= 0)
);

CREATE TABLE Status (
    CustomerID         INTEGER  NOT NULL,
    SatisfactionScore  SMALLINT,
    DeviceSatisfaction SMALLINT,
    PRIMARY KEY (CustomerID),
    FOREIGN KEY (CustomerID) REFERENCES Customers (CustomerID)
);
