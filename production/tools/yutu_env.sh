# Source this before running yutu:  . production/tools/yutu_env.sh
# Check it works:  yutu channel list --for mine   (this yutu version has no --mine flag)
# The app is in Testing, so the refresh token expires 7 days after it was made (renew in the OAuth Playground).
# Builds yutu's credential and token from three environment variables set in the
# cloud environment's settings (never in the repo or the chat):
#   YT_CLIENT_ID, YT_CLIENT_SECRET  - OAuth client (Web application) from Google Cloud
#   YT_REFRESH_TOKEN                - refresh token from the Google OAuth Playground
if [ -z "$YT_CLIENT_ID" ] || [ -z "$YT_CLIENT_SECRET" ] || [ -z "$YT_REFRESH_TOKEN" ]; then
  echo "yutu_env: YT_CLIENT_ID, YT_CLIENT_SECRET or YT_REFRESH_TOKEN is not set" >&2
else
  export YUTU_CREDENTIAL=$(python3 -c 'import json,os;print(json.dumps({"web":{"client_id":os.environ["YT_CLIENT_ID"],"client_secret":os.environ["YT_CLIENT_SECRET"],"auth_uri":"https://accounts.google.com/o/oauth2/auth","token_uri":"https://oauth2.googleapis.com/token","redirect_uris":["https://developers.google.com/oauthplayground"]}}))')
  export YUTU_CACHE_TOKEN=$(python3 -c 'import json,os;print(json.dumps({"access_token":"","token_type":"Bearer","refresh_token":os.environ["YT_REFRESH_TOKEN"],"expiry":"2000-01-01T00:00:00Z"}))')
fi
