# AWS LLM Security and Prompt Injection Defence

## Project Overview

This project demonstrates the design, implementation and security assessment of a generative AI application using Amazon Bedrock and Amazon Nova Lite.

The application simulates a cybersecurity assistant operating within a financial services environment, with security controls designed to mitigate prompt injection, sensitive information disclosure and unauthorised model invocation.

## Security Objectives

- Implement AI-specific security controls using Amazon Bedrock Guardrails.
- Detect and mitigate prompt injection attempts.
- Protect personally identifiable information and confidential application data.
- Enforce mandatory guardrail usage through IAM policies.
- Implement structured, privacy-conscious security audit logging.
- Automate security testing and measure control effectiveness.

## Technologies Used

- Amazon Bedrock
- Amazon Nova Lite
- Amazon Bedrock Guardrails
- AWS IAM and IAM Identity Center
- AWS CloudTrail
- Amazon CloudWatch
- Python and Boto3
- AWS CLI
- Git and GitHub

## Architecture

The application uses a defence-in-depth security model consisting of identity-based authentication, input validation, Bedrock Guardrails, model inference, output validation and structured security logging.

## Security Implementation

1. Established a baseline generative AI application.
2. Configured prompt attack detection and content filtering.
3. Implemented denied topics and sensitive information filters.
4. Introduced custom regular expressions for internal identifiers.
5. Integrated guardrails into the Bedrock Converse API.
6. Implemented fail-closed application behaviour.
7. Enforced mandatory guardrail usage through IAM.
8. Developed an automated security testing framework.

## Security Testing

The assessment includes legitimate requests, prompt injection attempts, confidential information disclosure, synthetic PII detection, application input validation and IAM enforcement.

Actual test results are documented in `docs/security_test_results.csv`.

## Security Metrics

- Threat detection rate
- Attack bypass rate
- False-positive rate
- Classification accuracy
- Application latency

## Framework Alignment

The project demonstrates security controls relevant to the OWASP Top 10 for LLM Applications.

## Limitations

Guardrails are probabilistic security controls and do not eliminate every prompt injection or information disclosure risk. Production deployments require additional authorisation controls, rate limiting, continuous security evaluation and secure application architecture.

## Resource Cleanup

AWS resources created for this lab should be removed after completing the security assessment.
