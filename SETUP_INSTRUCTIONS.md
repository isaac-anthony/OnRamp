# Setup Instructions

## Credentials to Add to .env File

Create a `.env` file in the root directory with the following:

```env
# Slack API
SLACK_API_TOKEN='your_slack_token_here'

# SmartSuite API
SMARTSUITE_API_KEY='your_smartsuite_key_here'
SMARTSUITE_API_TOKEN='your_smartsuite_token_here'

# Trello API
TRELLO_API_KEY='your_trello_key_here'
TRELLO_API_TOKEN='your_trello_token_here'

# Google API Credentials
# Option 1: Place credentials.json and token.json in root directory
# Option 2: Set paths below
# GOOGLE_CREDENTIALS_PATH='./credentials.json'
# GOOGLE_TOKEN_PATH='./token.json'
```

## Quick Setup Command

Run this in your terminal (from the OnRamp directory):

```bash
cat > .env << 'EOF'
SLACK_API_TOKEN='your_slack_token_here'
SMARTSUITE_API_KEY='your_smartsuite_key_here'
SMARTSUITE_API_TOKEN='your_smartsuite_token_here'
TRELLO_API_KEY='your_trello_key_here'
TRELLO_API_TOKEN='your_trello_token_here'
EOF
```

## Next Steps

After creating the `.env` file, you'll need to set up Google API credentials for Gmail, Google Sheets, and Google Calendar (see below).
