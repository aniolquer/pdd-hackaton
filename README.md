# Node Living: Zero-Touch Onboarding Agent (Demo)

An automated tenant identity verification system powered by AI agents and Prompt Driven Development (PDD).

## Overview

This demo showcases an agentic workflow that autonomously handles tenant onboarding:
1. Tenant submits application via web form
2. System sends email requesting ID document
3. AI agents validate document using OCR and policy compliance
4. System approves or rejects application with feedback

**Built with:** Python 3.10+, Streamlit, SQLite, Toolhouse.ai (Vision/OCR), Rtrvr.ai (Knowledge Base)

## Architecture

### Module Layers (Priority-based Dependency Graph)

**Layer 1 - Foundation:**
- `config.py` - Environment configuration management
- `database.py` - SQLite database operations
- `schema.sql` - Database schema definition
- `seed_data.py` - Mock policy PDF generator

**Layer 2 - Tools:**
- `email_gateway.py` - SMTP/IMAP email handling
- `document_scanner.py` - Toolhouse.ai OCR integration
- `policy_validator.py` - Rtrvr.ai policy compliance checks

**Layer 3 - Agents:**
- `solicitation_agent.py` - Sends welcome & document request emails
- `feedback_agent.py` - Monitors inbox for user replies
- `identity_verifier.py` - Validates ID documents

**Layer 4 - Decision:**
- `decision_engine.py` - Approves/rejects based on verification

**Layer 5 - Orchestration:**
- `orchestrator.py` - Asyncio event loop coordinator

**Layer 6 - UI:**
- `app.py` - Streamlit intake form and dashboard

### Data Flow

```
User Form Submission → Solicitation Agent → Email Sent
                                                ↓
User Email Reply → Feedback Agent → Document Scanner → Identity Verifier
                                                              ↓
                                                    Decision Engine
                                                              ↓
                                            Approval/Rejection Email
```

## Prerequisites

- Python 3.10 or higher
- Gmail account with App Password enabled
- Toolhouse.ai API key (for vision/OCR)
- Rtrvr.ai API key (for policy indexing)

## Installation

1. Clone the repository:
```bash
git clone https://github.com/aniolquer/pdd-hackaton.git
cd pdd-hackaton
```

2. Create virtual environment:
```bash
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate
```

3. Install dependencies:
```bash
pip install -r requirements.txt
```

4. Configure environment variables:
```bash
cp .env.example .env
# Edit .env with your credentials
```

5. Initialize database:
```bash
python -m src.database
```

6. Generate mock policy PDF:
```bash
python scripts/seed_data.py
```

## Running the Application

### Start the Streamlit UI:
```bash
streamlit run src/app.py
```

The application will be available at `http://localhost:8501`

### Start the Agent Orchestrator (in separate terminal):
```bash
python -m src.orchestrator
```

## Configuration

### Email Setup (Gmail)

1. Enable 2-factor authentication on your Google account
2. Generate an App Password: https://myaccount.google.com/apppasswords
3. Add credentials to `.env`:
```
SMTP_USER=your-email@gmail.com
SMTP_PASSWORD=your-16-char-app-password
IMAP_USER=your-email@gmail.com
IMAP_PASSWORD=your-16-char-app-password
```

### Toolhouse.ai Setup

1. Sign up at https://toolhouse.ai
2. Create a new project
3. Copy API key to `.env`:
```
TOOLHOUSE_API_KEY=your-key-here
```

### Rtrvr.ai Setup

1. Sign up at https://rtrvr.ai
2. Upload `src/mock_data/policy.pdf` to create an index
3. Copy index ID and API key to `.env`:
```
RTRVR_API_KEY=your-key-here
RTRVR_INDEX_ID=your-index-id
```

## Usage

### Test Scenario A: Success Path
1. Fill out the intake form with your email
2. Check your inbox for welcome email
3. Reply with a valid ID image (passport or national ID)
4. Receive approval email
5. Check dashboard to see status = APPROVED

### Test Scenario B: Blurry Image
1. Submit application
2. Reply with a black/blurry image
3. Receive correction email asking for clearer image
4. Re-submit valid image

### Test Scenario C: Policy Violation
1. Submit application
2. Reply with expired ID or underage ID
3. Receive rejection email with specific reason

## Project Structure

```
node-onboarding-demo/
├── src/
│   ├── agents/               # Agent modules
│   │   ├── solicitation_agent.py
│   │   ├── feedback_agent.py
│   │   ├── identity_verifier.py
│   │   └── decision_engine.py
│   ├── tools/                # Tool modules
│   │   ├── email_gateway.py
│   │   ├── document_scanner.py
│   │   └── policy_validator.py
│   ├── mock_data/            # Generated policy PDF
│   │   └── policy.pdf
│   ├── config.py             # Configuration management
│   ├── database.py           # SQLite operations
│   ├── orchestrator.py       # Event loop coordinator
│   └── app.py                # Streamlit UI
├── data/
│   ├── schema.sql            # Database schema
│   └── database.sqlite       # SQLite database (generated)
├── scripts/
│   └── seed_data.py          # Policy PDF generator
├── prompts/                  # PDD prompt files (generated)
├── requirements.txt          # Python dependencies
├── .env.example              # Environment template
└── README.md
```

## Database Schema

**applicants table:**
- id (INTEGER PRIMARY KEY)
- full_name (TEXT)
- email (TEXT)
- unit_number (TEXT)
- status (TEXT) - PENDING, REVIEWING, APPROVED, REJECTED
- created_at (DATETIME)

**logs table:**
- id (INTEGER PRIMARY KEY)
- applicant_email (TEXT)
- action (TEXT) - SENT_WELCOME, RECEIVED_DOC, SENT_REJECTION, etc.
- metadata (TEXT) - JSON with OCR results or error reasons
- timestamp (DATETIME)

## Compliance Rules (Mock Policy)

The system validates against these rules (stored in `policy.pdf`):
1. Tenant ID must not be expired
2. Tenant must be at least 18 years old
3. Accepted documents: Passports, National ID cards
4. Not accepted: Library cards, student IDs

## Development

### Running Tests:
```bash
pytest
```

### Code Formatting:
```bash
black src/
```

### Type Checking:
```bash
mypy src/
```

## Troubleshooting

**Email not sending:**
- Verify Gmail App Password is correct
- Check that 2FA is enabled on Google account
- Ensure SMTP port 587 is not blocked by firewall

**OCR not working:**
- Verify Toolhouse.ai API key is valid
- Check image file size (should be < 5MB)
- Ensure image format is JPG/PNG

**Policy validation failing:**
- Verify Rtrvr.ai index contains the policy PDF
- Check API key and index ID are correct

## Out of Scope (Demo Limitations)

- Real-time webhook listeners (simulated via Streamlit UI)
- Secure storage of ID images (processed and discarded)
- Production-grade styling (basic Streamlit UI)
- Multi-tenant support
- Audit logs retention policies

## Success Criteria

- [x] Streamlit form accepts applicant data
- [x] Welcome email sent to real inbox
- [x] Bad image triggers correction email
- [x] Good image triggers approval flow
- [x] Dashboard shows status updates

## License

Demo project for educational purposes.

## Contributors

Built with Prompt Driven Development (PDD) for the Node Living hackathon.
