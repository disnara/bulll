import discord
from discord.ext import commands
import asyncio
import os
import json
import uuid
from datetime import datetime, timezone
from typing import Dict, Any, Optional, List
import re
import qrcode
from io import BytesIO
import base64
from motor.motor_asyncio import AsyncIOMotorClient
from pymongo import DESCENDING
import aiohttp

# Bot configuration
intents = discord.Intents.default()
intents.message_content = True
intents.guilds = True
intents.guild_messages = True
intents.dm_messages = True

bot = commands.Bot(command_prefix='$', intents=intents, help_command=None)

# Database connection
MONGO_URL = os.getenv('MONGO_URL', 'mongodb://localhost:27017')
client = AsyncIOMotorClient(MONGO_URL)
db = client.tipplus_bot

# Supported tokens and chains
SUPPORTED_TOKENS = {
    'ETH': {'chain': 'ethereum', 'decimals': 18, 'symbol': 'ETH'},
    'BTC': {'chain': 'bitcoin', 'decimals': 8, 'symbol': 'BTC'},
    'SOL': {'chain': 'solana', 'decimals': 9, 'symbol': 'SOL'},
    'BNB': {'chain': 'bsc', 'decimals': 18, 'symbol': 'BNB'},
    'USDT': {'chain': 'ethereum', 'decimals': 6, 'symbol': 'USDT'},
    'XRP': {'chain': 'xrp', 'decimals': 6, 'symbol': 'XRP'}
}

CHAIN_NETWORKS = {
    'ethereum': 'Ethereum Mainnet',
    'bitcoin': 'Bitcoin Network',
    'solana': 'Solana Mainnet',
    'bsc': 'Binance Smart Chain',
    'xrp': 'XRP Ledger'
}

class WalletManager:
    """Simplified wallet manager for the bot"""
    
    @staticmethod
    async def generate_wallet(user_id: str, chain: str) -> Dict[str, Any]:
        """Generate a new wallet for a user on a specific chain"""
        # In a real implementation, this would use the wallet integration
        # For now, we'll generate mock wallet data
        wallet_id = str(uuid.uuid4())
        
        # Mock addresses for different chains
        if chain == 'ethereum' or chain == 'bsc':
            address = f"0x{uuid.uuid4().hex[:40]}"
        elif chain == 'bitcoin':
            address = f"bc1q{uuid.uuid4().hex[:39]}"
        elif chain == 'solana':
            address = f"{uuid.uuid4().hex[:44]}"
        elif chain == 'xrp':
            address = f"r{uuid.uuid4().hex[:33]}"
        else:
            address = f"{uuid.uuid4().hex[:40]}"
            
        return {
            'wallet_id': wallet_id,
            'address': address,
            'chain': chain,
            'balance': 0.0,
            'created_at': datetime.now(timezone.utc)
        }
    
    @staticmethod
    async def get_balance(address: str, token: str) -> float:
        """Get balance for an address and token"""
        # Mock balance - in real implementation, this would query blockchain
        return round(float(hash(address + token) % 1000) / 100, 4)
    
    @staticmethod
    async def send_transaction(from_addr: str, to_addr: str, amount: float, token: str) -> str:
        """Send a transaction"""
        # Mock transaction - return a fake tx hash
        return f"0x{uuid.uuid4().hex}"

class UserManager:
    """Manage user data and wallets"""
    
    @staticmethod
    async def get_or_create_user(user_id: int, username: str) -> Dict[str, Any]:
        """Get existing user or create new one"""
        user = await db.users.find_one({'user_id': user_id})
        
        if not user:
            # Create new user with wallets for all chains
            wallets = {}
            for chain in CHAIN_NETWORKS.keys():
                wallet = await WalletManager.generate_wallet(str(user_id), chain)
                wallets[chain] = wallet
            
            user = {
                'user_id': user_id,
                'username': username,
                'wallets': wallets,
                'total_tips_sent': 0.0,
                'total_tips_received': 0.0,
                'referral_code': str(uuid.uuid4())[:8].upper(),
                'referred_by': None,
                'referral_count': 0,
                'created_at': datetime.now(timezone.utc)
            }
            
            await db.users.insert_one(user)
            
        return user
    
    @staticmethod
    async def update_user_balance(user_id: int, token: str, amount: float, operation: str):
        """Update user balance after transaction"""
        if operation == 'add':
            await db.users.update_one(
                {'user_id': user_id},
                {'$inc': {f'balances.{token}': amount}}
            )
        elif operation == 'subtract':
            await db.users.update_one(
                {'user_id': user_id},
                {'$inc': {f'balances.{token}': -amount}}
            )

def generate_qr_code(address: str) -> BytesIO:
    """Generate QR code for wallet address"""
    qr = qrcode.QRCode(version=1, box_size=10, border=5)
    qr.add_data(address)
    qr.make(fit=True)
    
    img = qr.make_image(fill_color="black", back_color="white")
    buffer = BytesIO()
    img.save(buffer, format='PNG')
    buffer.seek(0)
    return buffer

@bot.event
async def on_ready():
    print(f'{bot.user} has landed! Ready to process crypto transactions.')
    print(f'Bot is in {len(bot.guilds)} servers')

@bot.event
async def on_message(message):
    if message.author == bot.user:
        return
    
    # Process commands
    await bot.process_commands(message)

@bot.command(name='help')
async def help_command(ctx):
    """Display help information"""
    embed = discord.Embed(
        title="🤖 Tip+ Bot Commands",
        description="The ultimate crypto tipping bot for Discord!",
        color=0x00ff88
    )
    
    embed.add_field(
        name="💰 Wallet Commands",
        value="`$deposit [token]` - Get wallet address (DM only)\n"
              "`$withdraw [token]` - Withdraw crypto\n"
              "`$balance` - Check your balances",
        inline=False
    )
    
    embed.add_field(
        name="💸 Transaction Commands", 
        value="`$tip @user [amount] [token]` - Tip another user\n"
              "`$swap [amount] [tokenA] [tokenB]` - Swap tokens\n"
              "`$buy [token] [amount]` - Buy crypto with fiat",
        inline=False
    )
    
    embed.add_field(
        name="📊 Community Commands",
        value="`$referral` - Get your referral info\n"
              "`$leaderboard` - View top users\n"
              "`$rules` - Server rules\n"
              "`$agreement` - Legal agreement",
        inline=False
    )
    
    embed.add_field(
        name="🔗 Supported Tokens",
        value="ETH, BTC, SOL, BNB, USDT, XRP",
        inline=False
    )
    
    embed.set_footer(text="Tip+ | The Future of Discord Tipping")
    await ctx.send(embed=embed)

@bot.command(name='deposit')
async def deposit(ctx, token: str = None):
    """Get deposit address (DM only)"""
    if not isinstance(ctx.channel, discord.DMChannel):
        await ctx.send("❌ Deposit command can only be used in DMs for security!")
        return
    
    if not token:
        await ctx.send("❌ Please specify a token: `$deposit [ETH/BTC/SOL/BNB/USDT/XRP]`")
        return
    
    token = token.upper()
    if token not in SUPPORTED_TOKENS:
        await ctx.send(f"❌ Unsupported token. Supported: {', '.join(SUPPORTED_TOKENS.keys())}")
        return
    
    user = await UserManager.get_or_create_user(ctx.author.id, ctx.author.name)
    chain = SUPPORTED_TOKENS[token]['chain']
    wallet = user['wallets'][chain]
    address = wallet['address']
    
    # Generate QR code
    qr_buffer = generate_qr_code(address)
    file = discord.File(qr_buffer, filename=f"{token}_deposit.png")
    
    embed = discord.Embed(
        title=f"💳 {token} Deposit Address",
        description=f"Send {token} to this address:",
        color=0x00ff88
    )
    
    embed.add_field(
        name="📍 Address",
        value=f"`{address}`",
        inline=False
    )
    
    embed.add_field(
        name="🌐 Network",
        value=CHAIN_NETWORKS[chain],
        inline=True
    )
    
    embed.add_field(
        name="⚠️ Important",
        value=f"Only send {token} on {CHAIN_NETWORKS[chain]}!",
        inline=True
    )
    
    embed.set_image(url=f"attachment://{token}_deposit.png")
    embed.set_footer(text="Tip+ | Keep your funds safe")
    
    await ctx.send(embed=embed, file=file)

@bot.command(name='withdraw')
async def withdraw(ctx, token: str = None):
    """Withdraw crypto from bot wallet"""
    if not token:
        await ctx.send("❌ Please specify a token: `$withdraw [ETH/BTC/SOL/BNB/USDT/XRP]`")
        return
    
    token = token.upper()
    if token not in SUPPORTED_TOKENS:
        await ctx.send(f"❌ Unsupported token. Supported: {', '.join(SUPPORTED_TOKENS.keys())}")
        return
    
    user = await UserManager.get_or_create_user(ctx.author.id, ctx.author.name)
    chain = SUPPORTED_TOKENS[token]['chain']
    wallet = user['wallets'][chain]
    
    # Get current balance
    balance = await WalletManager.get_balance(wallet['address'], token)
    
    if balance <= 0:
        await ctx.send(f"❌ You have no {token} to withdraw!")
        return
    
    embed = discord.Embed(
        title="🏧 Withdrawal Process",
        description=f"Current {token} balance: **{balance}**",
        color=0xff6b00
    )
    
    embed.add_field(
        name="Step 1️⃣",
        value="Please provide the withdrawal address:",
        inline=False
    )
    
    await ctx.send(embed=embed)
    
    def check(m):
        return m.author == ctx.author and m.channel == ctx.channel
    
    try:
        # Wait for address
        address_msg = await bot.wait_for('message', check=check, timeout=60.0)
        withdraw_address = address_msg.content.strip()
        
        # Validate address format (basic validation)
        if len(withdraw_address) < 20:
            await ctx.send("❌ Invalid address format!")
            return
        
        # Ask for amount
        embed = discord.Embed(
            title="🏧 Withdrawal Process",
            description=f"Address: `{withdraw_address}`\nBalance: **{balance} {token}**",
            color=0xff6b00
        )
        
        embed.add_field(
            name="Step 2️⃣",
            value="How much do you want to withdraw? (type 'all' for full balance)",
            inline=False
        )
        
        await ctx.send(embed=embed)
        
        # Wait for amount
        amount_msg = await bot.wait_for('message', check=check, timeout=60.0)
        amount_str = amount_msg.content.strip().lower()
        
        if amount_str == 'all':
            withdraw_amount = balance
        else:
            try:
                withdraw_amount = float(amount_str)
                if withdraw_amount <= 0 or withdraw_amount > balance:
                    await ctx.send("❌ Invalid amount!")
                    return
            except ValueError:
                await ctx.send("❌ Please enter a valid number!")
                return
        
        # Process withdrawal
        tx_hash = await WalletManager.send_transaction(
            wallet['address'], 
            withdraw_address, 
            withdraw_amount, 
            token
        )
        
        # Record transaction
        await db.transactions.insert_one({
            'type': 'withdrawal',
            'user_id': ctx.author.id,
            'token': token,
            'amount': withdraw_amount,
            'from_address': wallet['address'],
            'to_address': withdraw_address,
            'tx_hash': tx_hash,
            'timestamp': datetime.now(timezone.utc)
        })
        
        # Update user balance
        await UserManager.update_user_balance(ctx.author.id, token, withdraw_amount, 'subtract')
        
        embed = discord.Embed(
            title="✅ Withdrawal Successful",
            description=f"Withdrew **{withdraw_amount} {token}** to your address",
            color=0x00ff88
        )
        
        embed.add_field(
            name="🔗 Transaction Hash",
            value=f"`{tx_hash}`",
            inline=False
        )
        
        embed.add_field(
            name="📍 To Address",
            value=f"`{withdraw_address}`",
            inline=False
        )
        
        await ctx.send(embed=embed)
        
    except asyncio.TimeoutError:
        await ctx.send("❌ Withdrawal cancelled due to timeout.")

@bot.command(name='balance', aliases=['bal', 'bals'])
async def balance(ctx):
    """Check wallet balances"""
    user = await UserManager.get_or_create_user(ctx.author.id, ctx.author.name)
    
    embed = discord.Embed(
        title="💰 Your Wallet Balances",
        description=f"Balances for {ctx.author.mention}",
        color=0x00ff88
    )
    
    total_value_usd = 0
    for token, token_info in SUPPORTED_TOKENS.items():
        chain = token_info['chain']
        wallet = user['wallets'][chain]
        balance = await WalletManager.get_balance(wallet['address'], token)
        
        if balance > 0:
            # Mock USD value (in real implementation, fetch from price API)
            usd_value = balance * (hash(token) % 100 + 1)
            total_value_usd += usd_value
            
            embed.add_field(
                name=f"{token} ({CHAIN_NETWORKS[chain]})",
                value=f"**{balance}** {token}\n~${usd_value:.2f} USD",
                inline=True
            )
    
    if total_value_usd == 0:
        embed.add_field(
            name="🫙 Empty Wallet",
            value="No balances found. Use `$deposit` to add funds!",
            inline=False
        )
    else:
        embed.add_field(
            name="💎 Total Portfolio Value",
            value=f"**${total_value_usd:.2f} USD**",
            inline=False
        )
    
    embed.set_footer(text="Tip+ | Your crypto balances")
    await ctx.send(embed=embed)

@bot.command(name='tip')
async def tip(ctx, member: discord.Member = None, amount: str = None, token: str = None):
    """Tip another user"""
    if not member or not amount or not token:
        await ctx.send("❌ Usage: `$tip @user [amount] [token]`\nExample: `$tip @alice 0.1 ETH`")
        return
    
    if member == ctx.author:
        await ctx.send("❌ You can't tip yourself!")
        return
    
    if member.bot:
        await ctx.send("❌ You can't tip bots!")
        return
    
    token = token.upper()
    if token not in SUPPORTED_TOKENS:
        await ctx.send(f"❌ Unsupported token. Supported: {', '.join(SUPPORTED_TOKENS.keys())}")
        return
    
    try:
        tip_amount = float(amount)
        if tip_amount <= 0:
            await ctx.send("❌ Tip amount must be positive!")
            return
    except ValueError:
        await ctx.send("❌ Invalid amount format!")
        return
    
    # Get users
    sender = await UserManager.get_or_create_user(ctx.author.id, ctx.author.name)
    receiver = await UserManager.get_or_create_user(member.id, member.name)
    
    # Check sender balance
    chain = SUPPORTED_TOKENS[token]['chain']
    sender_wallet = sender['wallets'][chain]
    sender_balance = await WalletManager.get_balance(sender_wallet['address'], token)
    
    if sender_balance < tip_amount:
        await ctx.send(f"❌ Insufficient balance! You have {sender_balance} {token}")
        return
    
    # Process tip transaction
    tx_hash = await WalletManager.send_transaction(
        sender_wallet['address'],
        receiver['wallets'][chain]['address'],
        tip_amount,
        token
    )
    
    # Record transaction
    await db.transactions.insert_one({
        'type': 'tip',
        'sender_id': ctx.author.id,
        'receiver_id': member.id,
        'token': token,
        'amount': tip_amount,
        'tx_hash': tx_hash,
        'guild_id': ctx.guild.id if ctx.guild else None,
        'channel_id': ctx.channel.id,
        'timestamp': datetime.now(timezone.utc)
    })
    
    # Update user stats
    await db.users.update_one(
        {'user_id': ctx.author.id},
        {'$inc': {'total_tips_sent': tip_amount}}
    )
    await db.users.update_one(
        {'user_id': member.id},
        {'$inc': {'total_tips_received': tip_amount}}
    )
    
    # Success message
    embed = discord.Embed(
        title="💸 Tip Sent Successfully!",
        description=f"{ctx.author.mention} tipped {member.mention}",
        color=0x00ff88
    )
    
    embed.add_field(
        name="💰 Amount",
        value=f"**{tip_amount} {token}**",
        inline=True
    )
    
    embed.add_field(
        name="🌐 Network",
        value=CHAIN_NETWORKS[chain],
        inline=True
    )
    
    embed.add_field(
        name="🔗 Transaction",
        value=f"`{tx_hash[:16]}...`",
        inline=True
    )
    
    await ctx.send(embed=embed)

@bot.command(name='swap')
async def swap(ctx, amount: str = None, token_from: str = None, token_to: str = None):
    """Swap tokens using DEX aggregators"""
    if not amount or not token_from or not token_to:
        await ctx.send("❌ Usage: `$swap [amount] [tokenA] [tokenB]`\nExample: `$swap 0.1 ETH USDT`")
        return
    
    token_from = token_from.upper()
    token_to = token_to.upper()
    
    if token_from not in SUPPORTED_TOKENS or token_to not in SUPPORTED_TOKENS:
        await ctx.send(f"❌ Unsupported tokens. Supported: {', '.join(SUPPORTED_TOKENS.keys())}")
        return
    
    if token_from == token_to:
        await ctx.send("❌ Cannot swap the same token!")
        return
    
    try:
        swap_amount = float(amount)
        if swap_amount <= 0:
            await ctx.send("❌ Swap amount must be positive!")
            return
    except ValueError:
        await ctx.send("❌ Invalid amount format!")
        return
    
    user = await UserManager.get_or_create_user(ctx.author.id, ctx.author.name)
    
    # Check balance
    from_chain = SUPPORTED_TOKENS[token_from]['chain']
    user_balance = await WalletManager.get_balance(user['wallets'][from_chain]['address'], token_from)
    
    if user_balance < swap_amount:
        await ctx.send(f"❌ Insufficient {token_from} balance! You have {user_balance}")
        return
    
    # Mock swap rate calculation
    swap_rate = float(hash(token_from + token_to) % 100 + 1) / 10
    output_amount = swap_amount * swap_rate
    
    embed = discord.Embed(
        title="🔄 Token Swap Quote",
        description="Review your swap details:",
        color=0x3498db
    )
    
    embed.add_field(
        name="📊 Swap Details",
        value=f"**{swap_amount} {token_from}** → **{output_amount:.6f} {token_to}**",
        inline=False
    )
    
    embed.add_field(
        name="📈 Rate",
        value=f"1 {token_from} = {swap_rate} {token_to}",
        inline=True
    )
    
    embed.add_field(
        name="💰 You'll Receive",
        value=f"**{output_amount:.6f} {token_to}**",
        inline=True
    )
    
    embed.add_field(
        name="⚠️ Confirm Swap",
        value="React with ✅ to confirm or ❌ to cancel",
        inline=False
    )
    
    message = await ctx.send(embed=embed)
    await message.add_reaction('✅')
    await message.add_reaction('❌')
    
    def check(reaction, user):
        return user == ctx.author and str(reaction.emoji) in ['✅', '❌'] and reaction.message.id == message.id
    
    try:
        reaction, _ = await bot.wait_for('reaction_add', check=check, timeout=30.0)
        
        if str(reaction.emoji) == '✅':
            # Process swap
            tx_hash = f"0x{uuid.uuid4().hex}"
            
            # Record transaction
            await db.transactions.insert_one({
                'type': 'swap',
                'user_id': ctx.author.id,
                'token_from': token_from,
                'token_to': token_to,
                'amount_from': swap_amount,
                'amount_to': output_amount,
                'rate': swap_rate,
                'tx_hash': tx_hash,
                'timestamp': datetime.now(timezone.utc)
            })
            
            embed = discord.Embed(
                title="✅ Swap Successful!",
                description=f"Swapped **{swap_amount} {token_from}** for **{output_amount:.6f} {token_to}**",
                color=0x00ff88
            )
            
            embed.add_field(
                name="🔗 Transaction Hash",
                value=f"`{tx_hash}`",
                inline=False
            )
            
            await message.edit(embed=embed)
        else:
            embed = discord.Embed(
                title="❌ Swap Cancelled",
                description="Swap operation was cancelled by user.",
                color=0xff4757
            )
            await message.edit(embed=embed)
            
    except asyncio.TimeoutError:
        embed = discord.Embed(
            title="⏰ Swap Timeout",
            description="Swap cancelled due to timeout.",
            color=0xff4757
        )
        await message.edit(embed=embed)

@bot.command(name='buy')
async def buy_crypto(ctx, token: str = None, amount: str = None):
    """Buy crypto with fiat using MoonPay"""
    if not token or not amount:
        await ctx.send("❌ Usage: `$buy [token] [amount]`\nExample: `$buy ETH 100` (amount in USD)")
        return
    
    token = token.upper()
    if token not in SUPPORTED_TOKENS:
        await ctx.send(f"❌ Unsupported token. Supported: {', '.join(SUPPORTED_TOKENS.keys())}")
        return
    
    try:
        usd_amount = float(amount)
        if usd_amount < 20:  # MoonPay minimum
            await ctx.send("❌ Minimum purchase amount is $20 USD")
            return
        if usd_amount > 20000:  # Safety limit
            await ctx.send("❌ Maximum purchase amount is $20,000 USD")
            return
    except ValueError:
        await ctx.send("❌ Invalid amount format!")
        return
    
    user = await UserManager.get_or_create_user(ctx.author.id, ctx.author.name)
    chain = SUPPORTED_TOKENS[token]['chain']
    wallet_address = user['wallets'][chain]['address']
    
    # Mock crypto amount calculation
    crypto_price = float(hash(token) % 1000 + 100)  # Mock price
    crypto_amount = usd_amount / crypto_price
    
    embed = discord.Embed(
        title="💳 Buy Crypto with MoonPay",
        description=f"Purchase **{token}** with fiat currency",
        color=0x6c5ce7
    )
    
    embed.add_field(
        name="💰 Purchase Details",
        value=f"**${usd_amount} USD** → **{crypto_amount:.6f} {token}**",
        inline=False
    )
    
    embed.add_field(
        name="📍 Receiving Address",
        value=f"`{wallet_address}`",
        inline=False
    )
    
    embed.add_field(
        name="🌐 Network",
        value=CHAIN_NETWORKS[chain],
        inline=True
    )
    
    embed.add_field(
        name="💳 Payment",
        value="Credit Card, Bank Transfer",
        inline=True
    )
    
    # Create mock MoonPay URL
    moonpay_url = f"https://buy.moonpay.com/?apiKey=pk_test_123&currencyCode={token.lower()}&walletAddress={wallet_address}&baseCurrencyAmount={usd_amount}"
    
    embed.add_field(
        name="🔗 Complete Purchase",
        value=f"[Click here to buy on MoonPay]({moonpay_url})",
        inline=False
    )
    
    embed.set_footer(text="Tip+ | Powered by MoonPay")
    
    await ctx.send(embed=embed)

@bot.command(name='referral')
async def referral(ctx):
    """Get referral information"""
    user = await UserManager.get_or_create_user(ctx.author.id, ctx.author.name)
    
    embed = discord.Embed(
        title="🎯 Your Referral Program",
        description="Earn rewards by inviting friends!",
        color=0xe17055
    )
    
    embed.add_field(
        name="🔗 Your Referral Code",
        value=f"`{user['referral_code']}`",
        inline=True
    )
    
    embed.add_field(
        name="👥 Total Referrals",
        value=f"**{user['referral_count']}** users",
        inline=True
    )
    
    embed.add_field(
        name="💰 Rewards Earned",
        value="**0.005 ETH** (Coming Soon!)",
        inline=True
    )
    
    embed.add_field(
        name="📢 How to Refer",
        value=f"Share this message:\n`Join Tip+ and use referral code {user['referral_code']} for bonus rewards!`",
        inline=False
    )
    
    embed.add_field(
        name="🎁 Referral Rewards",
        value="• **You:** 0.001 ETH per referral\n• **Friend:** Welcome bonus\n• **Bonus:** Extra rewards at milestones",
        inline=False
    )
    
    await ctx.send(embed=embed)

@bot.command(name='leaderboard', aliases=['lb', 'top'])
async def leaderboard(ctx, category: str = 'tips'):
    """View leaderboards"""
    category = category.lower()
    
    if category not in ['tips', 'referrals', 'volume']:
        await ctx.send("❌ Available categories: `tips`, `referrals`, `volume`")
        return
    
    if category == 'tips':
        # Top tippers
        users = await db.users.find().sort('total_tips_sent', DESCENDING).limit(10).to_list(length=10)
        title = "🏆 Top Tippers"
        field_name = "💸 Tips Sent"
        
    elif category == 'referrals':
        # Top referrers
        users = await db.users.find().sort('referral_count', DESCENDING).limit(10).to_list(length=10)
        title = "🎯 Top Referrers"
        field_name = "👥 Referrals"
        
    else:  # volume
        # Top by total volume (tips sent + received)
        pipeline = [
            {'$addFields': {'total_volume': {'$add': ['$total_tips_sent', '$total_tips_received']}}},
            {'$sort': {'total_volume': -1}},
            {'$limit': 10}
        ]
        users = await db.users.aggregate(pipeline).to_list(length=10)
        title = "📊 Top Volume"
        field_name = "💰 Total Volume"
    
    embed = discord.Embed(
        title=title,
        description="Top performers in the community!",
        color=0xf39c12
    )
    
    if not users:
        embed.add_field(
            name="🫙 No Data",
            value="No users found in this category yet!",
            inline=False
        )
    else:
        leaderboard_text = ""
        for i, user in enumerate(users, 1):
            username = user.get('username', f"User#{user['user_id']}")
            
            if category == 'tips':
                value = f"{user.get('total_tips_sent', 0):.4f}"
            elif category == 'referrals':
                value = str(user.get('referral_count', 0))
            else:  # volume
                value = f"{user.get('total_volume', 0):.4f}"
            
            medal = "🥇" if i == 1 else "🥈" if i == 2 else "🥉" if i == 3 else f"{i}."
            leaderboard_text += f"{medal} **{username}** - {value}\n"
        
        embed.add_field(
            name=field_name,
            value=leaderboard_text,
            inline=False
        )
    
    embed.set_footer(text="Tip+ | Community Leaderboard")
    await ctx.send(embed=embed)

@bot.command(name='rules')
async def rules(ctx):
    """Display server rules"""
    embed = discord.Embed(
        title="📋 Tip+ Community Rules",
        description="Keep the community safe and fun for everyone!",
        color=0x2d3436
    )
    
    rules_text = """
    **1. 🚫 No Spam or Abuse**
    Don't spam commands or abuse the tipping system
    
    **2. 💰 Be Responsible**
    Only tip amounts you can afford to lose
    
    **3. 🔒 Keep Keys Safe**
    Never share private keys or seed phrases
    
    **4. 🤝 Be Respectful**
    Treat all community members with respect
    
    **5. 📢 No Shilling**
    Don't promote other projects without permission
    
    **6. ⚖️ Follow Discord ToS**
    All Discord Terms of Service apply
    
    **7. 🎯 Use Correct Channels**
    Keep bot commands in designated channels
    
    **8. 🚨 Report Issues**
    Report bugs or suspicious activity to admins
    """
    
    embed.add_field(
        name="📜 Community Guidelines",
        value=rules_text,
        inline=False
    )
    
    embed.add_field(
        name="⚠️ Violations",
        value="Breaking rules may result in warnings, mutes, or bans from using Tip+",
        inline=False
    )
    
    embed.set_footer(text="Tip+ | Building a better crypto community")
    await ctx.send(embed=embed)

@bot.command(name='agreement')
async def agreement(ctx):
    """Display legal agreement"""
    embed = discord.Embed(
        title="⚖️ Tip+ Legal Agreement",
        description="Terms and conditions for using Tip+ bot",
        color=0x636e72
    )
    
    agreement_text = """
    **By using Tip+ bot, you agree to:**
    
    🔸 Use the service at your own risk
    🔸 Be responsible for your own funds
    🔸 Not hold developers liable for losses
    🔸 Comply with local laws and regulations
    🔸 Use the service for lawful purposes only
    🔸 Not attempt to exploit or hack the system
    🔸 Understand that transactions may be irreversible
    🔸 Keep your account secure and confidential
    
    **Disclaimer:**
    Tip+ is experimental software. Use with caution.
    Cryptocurrency transactions carry inherent risks.
    Past performance does not guarantee future results.
    
    **Support:**
    For legal questions, contact our support team.
    """
    
    embed.add_field(
        name="📄 Terms of Service",
        value=agreement_text,
        inline=False
    )
    
    embed.add_field(
        name="🗓️ Last Updated",
        value="December 2024",
        inline=True
    )
    
    embed.add_field(
        name="📧 Contact",
        value="legal@tipplus.bot",
        inline=True
    )
    
    embed.set_footer(text="Tip+ | Legal & Compliance")
    await ctx.send(embed=embed)

# Error handling
@bot.event
async def on_command_error(ctx, error):
    if isinstance(error, commands.CommandNotFound):
        return  # Ignore unknown commands
    elif isinstance(error, commands.MissingRequiredArgument):
        await ctx.send(f"❌ Missing required argument: {error.param}")
    elif isinstance(error, commands.BadArgument):
        await ctx.send("❌ Invalid argument provided!")
    elif isinstance(error, commands.CommandOnCooldown):
        await ctx.send(f"⏰ Command on cooldown. Try again in {error.retry_after:.2f} seconds.")
    else:
        print(f"Error: {error}")
        await ctx.send("❌ An error occurred while processing your command.")

# Run the bot
if __name__ == "__main__":
    TOKEN = os.getenv('DISCORD_TOKEN', 'MTQxNDU1MDg2NTIyMTY0ODQ1NA.GA0DOl._lLgewKNuiNU38eKeg2-XvGPaWMoHvcFwLXcN4')
    bot.run(TOKEN)