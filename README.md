# FF Guild Glory Bot

## Railway deploy
1. Push this repo to GitHub (private).
2. Deploy kaifcodec/freefire-jwt-generator-api as a second service, rename it `jwt`.
3. New service from this repo, region **Singapore**, attach volume at `/data`.
4. Variables: GUILD_ID, REGION, ACCOUNTS, JWT_API=http://jwt.railway.internal:3000
5. Deploy. Check `/health`, then `/status`.

## If guild join fails
Tune P_JOIN_GUILD and F_GUILD_ID in config.py. Capture real traffic with
mitmproxy or HTTP Toolkit on a phone and compare field numbers.

## Caps
80 glory/account/day, 4 per match -> 20 matches. Two accounts in a squad
share the glory, so keep 4+ accounts for a stable rotation.
