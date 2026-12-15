Feature: Code analysis conversation
  As a developer
  I want to paste code and ask about it
  So that I get an explanation and can follow up

  Scenario: Analyze a snippet and see it in history
    Given the API is running with a fake LLM
    When I POST an analysis request with code and a question
    Then I receive an answer and a session id
    And the exchange appears in history for that session

  Scenario: Oversized code is rejected
    Given the API is running with a fake LLM
    When I POST code larger than 20000 characters
    Then the API responds 422

  Scenario: Health check reports healthy
    Given the API is running with a fake LLM
    When I GET /health
    Then the status is "healthy"
