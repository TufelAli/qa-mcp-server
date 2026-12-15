Feature: Payment Settlement Coverage

  @REQ-01
  Scenario: Initiate valid USD Fedwire payment
    Given an authenticated Cash Ops operator
    When a USD wire is submitted
    Then status transitions to PENDING_RELEASE

  @REQ-02
  Scenario: Reject duplicate idempotency key
    Given an existing payment key
    When the payment is replayed
    Then HTTP 409 Conflict is returned
