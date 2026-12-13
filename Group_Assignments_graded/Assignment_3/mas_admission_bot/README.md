
# MAS Admission Assistant

## Overview

This project implements a Rasa based chatbot to assist prospective
students with admission questions about the MSc Autonomous Systems
(MAS) programme at Hochschule Bonn Rhein Sieg (H-BRS).

Developed for HCICR Assignment 3, Task 2.

## Features

The chatbot provides information about:

- Admission eligibility and academic requirements
- Application procedures
- Application deadlines
- English language requirements
- Required application documents
- Tuition fees and semester contributions
- MAS programme information
- Out of scope question handling


### Custom Python Action (Bonus)

The chatbot includes a country-specific application
checklist implemented using the Rasa SDK.

The feature uses:
- A Rasa form to collect the applicant's degree country.
- A text slot (`degree_country`) to store the answer.
- A Python custom action (`action_application_checklist`).
- Conditional logic to generate country-specific guidance.

Example conversation:

User: Can you generate an application checklist?

Bot: In which country did you complete your bachelor's degree?

User: India

Bot: MAS Application Checklist - India
     [Standard documents and APS guidance]

The custom action supports specific guidance for:
- India
- China
- Vietnam
- Pakistan
- Germany

For other countries, it provides general document guidance.

The country slot is reset after each checklist so that
students can request another checklist for a different country.

Country-specific guidance is informational and should
be verified against the official H-BRS admission requirements.


## Technologies

- Python 3.10
- Rasa Open Source 3.6.21
- Rasa SDK 3.6.2
- YAML
- Python

## Project Files

- `config.yml`: NLU pipeline and dialogue policies
- `domain.yml`: Intents, responses and custom actions
- `data/nlu.yml`: Intent training examples
- `data/rules.yml`: Conversation rules
- `data/stories.yml`: Example conversations
- `actions/actions.py`: Custom Python action
- `endpoints.yml`: Action server configuration
- `credentials.yml`: Channel configuration

## Installation

Use Python 3.10 and create a virtual environment.

Install the required dependencies:

    python -m pip install rasa==3.6.21 rasa-sdk==3.6.2

## Running the Chatbot

From the project folder:

1. Train the model:

       rasa train

2. Start the custom action server in Terminal 1:

       rasa run actions

3. Start the chatbot in Terminal 2:

       rasa shell --endpoints endpoints.yml


## Example Questions

- What are the admission requirements for MAS?
- Can I apply with a mechanical engineering degree?
- How can an international student apply for MAS?
- When is the application deadline?
- Do I need IELTS?
- What documents are required?
- How much does MAS cost?
- Can you tell me about the MAS programme?
- Can you generate an admission checklist?
- Can you generate another application checklist?
- Thank you for your help


## Information Source

Official H-BRS MAS admission website:

https://www.h-brs.de/en/inf/admission-application-master-autonomous-systems

Programme information:

https://www.h-brs.de/en/inf/study/master/autonomous-systems

## Limitations

This is an intent-based chatbot rather than a generative
language model. It answers supported admission questions
using predefined responses and a Python custom action.

Admission requirements and deadlines may change.
Applicants should verify current information on the
official university website.

The application checklist is general rather than
personalized to an individual applicant.
