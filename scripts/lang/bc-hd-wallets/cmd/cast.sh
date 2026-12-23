#!/bin/sh
# Foundry's own BIP-39/BIP-32 code gives the same addresses as sims/wallet.py
W="ozone drill grab fiber curtain grace pudding thank cruise elder eight picnic"
for p in "m/44'/60'/0'/0/0" "m/44'/60'/0'/0/1" "m/44'/60'/1'/0/0" "m/0'/0/0"; do
  cast wallet address --private-key "$(cast wallet private-key "$W" "$p")"
done
cast wallet address --private-key "$(cast wallet private-key --mnemonic "$W" --mnemonic-passphrase river --mnemonic-derivation-path "m/44'/60'/0'/0/0")"
