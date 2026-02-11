#!/bin/bash

# GPG Commit Signing Setup Script
# This script helps set up GPG signing for Git commits

echo "================================================"
echo "       GPG Commit Signing Setup for GitHub     "
echo "================================================"
echo ""

# Get current Git config
GIT_NAME=$(git config --global user.name)
GIT_EMAIL=$(git config --global user.email)

echo "Current Git Configuration:"
echo "  Name: $GIT_NAME"
echo "  Email: $GIT_EMAIL"
echo ""

# Step 1: Check if GPG is installed
echo "Step 1: Checking GPG installation..."
if command -v gpg &> /dev/null; then
    GPG_VERSION=$(gpg --version | head -1)
    echo "✓ GPG is installed: $GPG_VERSION"
else
    echo "✗ GPG is not installed. Please install GPG first."
    echo "  On macOS: brew install gnupg"
    exit 1
fi
echo ""

# Step 2: Check for existing keys
echo "Step 2: Checking for existing GPG keys..."
EXISTING_KEYS=$(gpg --list-secret-keys --keyid-format=long 2>/dev/null | grep "sec" | wc -l)
if [ "$EXISTING_KEYS" -gt 0 ]; then
    echo "Found existing GPG keys:"
    gpg --list-secret-keys --keyid-format=long
    echo ""
    read -p "Do you want to create a new key anyway? (y/n): " CREATE_NEW
    if [ "$CREATE_NEW" != "y" ]; then
        echo "Using existing key. Skipping key generation."
        echo ""
        echo "To get your key ID, look for the string after 'rsa4096/' in the output above"
        echo "Example: sec   rsa4096/3AA5C34371567BD2"
        echo "         Your key ID would be: 3AA5C34371567BD2"
        echo ""
        read -p "Enter your GPG key ID: " KEY_ID
    fi
else
    echo "No existing GPG keys found."
    CREATE_NEW="y"
fi
echo ""

# Step 3: Generate new key if needed
if [ "$CREATE_NEW" = "y" ]; then
    echo "Step 3: Generating new GPG key..."
    echo ""
    echo "This will open an interactive prompt. Please select:"
    echo "  1. Type: (1) RSA and RSA"
    echo "  2. Key size: 4096"
    echo "  3. Expiration: 2y (2 years)"
    echo "  4. Name: $GIT_NAME"
    echo "  5. Email: $GIT_EMAIL"
    echo "  6. Comment: (optional, can leave blank)"
    echo "  7. Passphrase: Choose a strong passphrase"
    echo ""
    echo "Press Enter to continue..."
    read
    
    # Generate key
    gpg --full-generate-key
    
    echo ""
    echo "Key generation complete!"
    echo ""
    
    # Get the new key ID
    echo "Your GPG keys:"
    gpg --list-secret-keys --keyid-format=long
    echo ""
    echo "Look for the string after 'rsa4096/' in the output above"
    echo "Example: sec   rsa4096/3AA5C34371567BD2"
    echo "         Your key ID would be: 3AA5C34371567BD2"
    echo ""
    read -p "Enter your new GPG key ID: " KEY_ID
fi

# Step 4: Configure Git
echo ""
echo "Step 4: Configuring Git to use GPG key..."
git config --global user.signingkey $KEY_ID
git config --global commit.gpgsign true
git config --global gpg.program $(which gpg)
echo "✓ Git configured to use GPG key: $KEY_ID"
echo ""

# Step 5: Export public key
echo "Step 5: Exporting public key for GitHub..."
echo ""
echo "Your public key (copy everything including BEGIN and END lines):"
echo "================================================================"
gpg --armor --export $KEY_ID
echo "================================================================"
echo ""
echo "TO ADD THIS KEY TO GITHUB:"
echo "1. Copy the entire public key above (including BEGIN and END lines)"
echo "2. Go to: https://github.com/settings/keys"
echo "3. Click 'New GPG key'"
echo "4. Give it a title (e.g., 'MacBook GPG Key')"
echo "5. Paste the public key"
echo "6. Click 'Add GPG key'"
echo ""

# Step 6: Setup GPG TTY
echo "Step 6: Setting up GPG TTY for terminal..."
echo ""
echo "Adding GPG_TTY export to your shell profile..."

# Detect shell and update appropriate profile
if [ -n "$ZSH_VERSION" ]; then
    SHELL_PROFILE="$HOME/.zshrc"
elif [ -n "$BASH_VERSION" ]; then
    SHELL_PROFILE="$HOME/.bash_profile"
else
    SHELL_PROFILE="$HOME/.profile"
fi

# Check if GPG_TTY is already set
if ! grep -q "export GPG_TTY" "$SHELL_PROFILE" 2>/dev/null; then
    echo "" >> "$SHELL_PROFILE"
    echo "# GPG TTY for commit signing" >> "$SHELL_PROFILE"
    echo 'export GPG_TTY=$(tty)' >> "$SHELL_PROFILE"
    echo "✓ Added GPG_TTY to $SHELL_PROFILE"
else
    echo "✓ GPG_TTY already configured in $SHELL_PROFILE"
fi

# Export for current session
export GPG_TTY=$(tty)
echo ""

# Step 7: Test configuration
echo "Step 7: Testing GPG configuration..."
echo ""
echo "Creating a test file and signature..."
echo "Test message" > /tmp/gpg_test.txt
if gpg --clearsign /tmp/gpg_test.txt 2>/dev/null; then
    echo "✓ GPG signing works!"
    rm -f /tmp/gpg_test.txt /tmp/gpg_test.txt.asc
else
    echo "⚠ GPG signing test failed. You may need to:"
    echo "  1. Restart your terminal"
    echo "  2. Run: gpgconf --kill gpg-agent"
    echo "  3. Run: gpg-agent --daemon"
fi
echo ""

# Final summary
echo "================================================"
echo "            Setup Complete Summary              "
echo "================================================"
echo ""
echo "✓ GPG Key ID: $KEY_ID"
echo "✓ Git configured for signing"
echo "✓ GPG_TTY configured"
echo ""
echo "NEXT STEPS:"
echo "1. Copy the public key above and add it to GitHub"
echo "2. Restart your terminal or run: source $SHELL_PROFILE"
echo "3. Test with a signed commit:"
echo "   git commit -S -m \"test: GPG signing verification\""
echo ""
echo "TO VERIFY SIGNATURES:"
echo "   git log --show-signature -1"
echo ""
echo "TROUBLESHOOTING:"
echo "If you get 'failed to sign' errors:"
echo "  - Restart terminal"
echo "  - Run: export GPG_TTY=\$(tty)"
echo "  - Run: gpgconf --kill gpg-agent && gpg-agent --daemon"
echo ""
echo "Your staged files are ready to commit!"
echo "Use: git commit -S -m \"your commit message\""
echo ""