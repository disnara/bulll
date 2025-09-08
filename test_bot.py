#!/usr/bin/env python3
"""
Quick test script to verify bot components work correctly
"""
import asyncio
import sys
import os
sys.path.append('/app/discord_bot')

async def test_wallet_manager():
    """Test the WalletManager class"""
    from bot import WalletManager
    
    print("🧪 Testing WalletManager...")
    
    # Test wallet generation
    wallet = await WalletManager.generate_wallet("test_user", "ethereum")
    print(f"✅ Generated Ethereum wallet: {wallet['address'][:10]}...")
    
    # Test balance checking
    balance = await WalletManager.get_balance(wallet['address'], "ETH")
    print(f"✅ Balance check working: {balance} ETH")
    
    # Test transaction simulation
    tx_hash = await WalletManager.send_transaction(
        wallet['address'], 
        "0x742d35Cc6634C0532925a3b8D2a53A4D3D5b2a3b", 
        0.1, 
        "ETH"
    )
    print(f"✅ Transaction simulation: {tx_hash[:10]}...")

async def test_user_manager():
    """Test the UserManager class"""
    from bot import UserManager
    
    print("\n🧪 Testing UserManager...")
    
    # Test user creation
    user = await UserManager.get_or_create_user(12345, "testuser")
    print(f"✅ User created with referral code: {user['referral_code']}")
    print(f"✅ User has {len(user['wallets'])} wallets across different chains")
    
    # Test wallet addresses
    for chain, wallet in user['wallets'].items():
        print(f"   {chain}: {wallet['address'][:15]}...")

def test_supported_tokens():
    """Test supported tokens configuration"""
    from bot import SUPPORTED_TOKENS, CHAIN_NETWORKS
    
    print("\n🧪 Testing Token Configuration...")
    print(f"✅ Supported tokens: {', '.join(SUPPORTED_TOKENS.keys())}")
    print(f"✅ Supported chains: {', '.join(CHAIN_NETWORKS.keys())}")
    
    for token, info in SUPPORTED_TOKENS.items():
        print(f"   {token}: {info['chain']} chain, {info['decimals']} decimals")

def test_qr_generation():
    """Test QR code generation"""
    from bot import generate_qr_code
    
    print("\n🧪 Testing QR Code Generation...")
    test_address = "0x742d35Cc6634C0532925a3b8D2a53A4D3D5b2a3b"
    qr_buffer = generate_qr_code(test_address)
    print(f"✅ QR code generated, buffer size: {len(qr_buffer.getvalue())} bytes")

async def main():
    """Run all tests"""
    print("🚀 Starting Tip+ Bot Component Tests\n")
    
    try:
        # Test configuration
        test_supported_tokens()
        
        # Test QR generation
        test_qr_generation()
        
        # Test async components
        await test_wallet_manager()
        await test_user_manager()
        
        print("\n🎉 All tests passed! Bot components are working correctly.")
        print("✅ Ready to deploy to Discord!")
        
    except Exception as e:
        print(f"\n❌ Test failed: {str(e)}")
        return False
    
    return True

if __name__ == "__main__":
    success = asyncio.run(main())
    if not success:
        sys.exit(1)