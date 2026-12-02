# Claude Code: add the server, then run /mcp in Claude Code and approve FixtureOdds in the browser.
claude mcp add --transport http fixtureodds https://fixtureodds.com/mcp

# Or with an API key instead of signing in:
# claude mcp add --transport http fixtureodds https://fixtureodds.com/mcp --header "Authorization: Bearer $FIXTUREODDS_KEY"
