# Tip+ Discord Bot

The ultimate crypto-native Discord tipping bot that replaces tip.cc and goes beyond!

## Features

### 🔁 Wallet & Transactions
- `$tip @user [amount] [token]` - Fast cross-chain tipping
- `$deposit [Currency]` - Show wallet address + QR code (DM only)
- `$withdraw [token]` - Interactive withdrawal process
- `$balance` - Display wallet balances across chains
- `$swap [amount] [tokenA] [tokenB]` - Token swaps via DEX
- `$buy [token] [amount]` - Buy crypto via MoonPay

### 📊 Community & Growth
- `$referral` - Track invites and reward users
- `$leaderboard` - Show top tippers, referrers, holders
- `$rules` - Display community rules
- `$agreement` - Legal templates

### 🌐 Supported Chains & Tokens
- **Ethereum (ETH)** - ETH, USDT
- **Bitcoin (BTC)** - BTC
- **Solana (SOL)** - SOL
- **Binance Smart Chain (BSC)** - BNB
- **XRP Ledger** - XRP

## Installation

1. Install Python 3.8+
2. Install dependencies:
   ```bash
   pip install -r requirements.txt
   ```

3. Set up environment variables in `.env`:
   ```
   DISCORD_TOKEN=your_discord_bot_token
   MONGO_URL=mongodb://localhost:27017
   MOONPAY_API_KEY=your_moonpay_key
   ```

4. Run the bot:
   ```bash
   python bot.py
   ```

## Configuration

### Discord Bot Setup
1. Go to https://discord.com/developers/applications
2. Create a new application
3. Go to "Bot" section and create a bot
4. Copy the bot token to your `.env` file
5. Enable "Message Content Intent" in bot settings

### MongoDB Setup
- Install MongoDB locally or use MongoDB Atlas
- Update `MONGO_URL` in `.env` file

### MoonPay Integration
1. Sign up at https://moonpay.com/business
2. Get API keys from developer dashboard
3. Add keys to `.env` file

## Bot Permissions Required
- Send Messages
- Read Message History
- Use External Emojis
- Add Reactions
- Attach Files
- Embed Links

## Commands

### Wallet Commands
- `$help` - Display all commands
- `$deposit ETH` - Get ETH deposit address (DM only)
- `$withdraw BTC` - Withdraw Bitcoin
- `$balance` - Check all balances

### Transaction Commands
- `$tip @alice 0.1 ETH` - Tip 0.1 ETH to Alice
- `$swap 0.1 ETH USDT` - Swap ETH for USDT
- `$buy ETH 100` - Buy $100 worth of ETH

### Community Commands
- `$referral` - Get your referral code
- `$leaderboard tips` - View top tippers
- `$rules` - Community guidelines
- `$agreement` - Legal terms

## Security Features
- DM-only deposit addresses
- Transaction confirmations
- Rate limiting
- Input validation
- Secure key management

## Tech Stack
- **Discord.py** - Discord bot framework
- **MongoDB** - Database for user data
- **Motor** - Async MongoDB driver
- **QRCode** - QR code generation
- **MoonPay** - Fiat-to-crypto onramp

## Support

For support, join our Discord server or contact:
- Email: support@tipplus.bot
- Twitter: @TipPlusBot

## Legal

This bot is experimental software. Use at your own risk.
Cryptocurrency transactions are irreversible.
See `$agreement` for full terms.

## Contributing

1. Fork the repository
2. Create a feature branch
3. Make your changes
4. Submit a pull request

## License

MIT License - see LICENSE file for details.