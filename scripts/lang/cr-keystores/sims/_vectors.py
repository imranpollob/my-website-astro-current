"""Test vectors copied by script from the Web3 Secret Storage Definition (ethereum.org), section Test Vectors.
https://ethereum.org/developers/docs/data-structures-and-encoding/web3-secret-storage/
The page prints the secret without its leading zero (63 hex digits), so it is kept as printed.

The page's scrypt example does not reproduce (its mac does not match its own password and parameters), so
SCRYPT_FILE is test2 of ethereum/tests KeyStoreTests/basic_tests.json instead (also geth's
accounts/keystore/testdata/v3_test_vector.json):
https://raw.githubusercontent.com/ethereum/tests/develop/KeyStoreTests/basic_tests.json"""

PASSWORD = 'testpassword'
ADDRESS = '008aeeda4d805471df9b2a5b0f38a0c3bcba786b'
SECRET_AS_PRINTED = '7a28b5ba57c53603b0b07b56bba752f7784bf506fa95edc395f5cf6c7514fe9d'

PBKDF2_FILE = {
    "crypto": {
        "cipher": "aes-128-ctr",
        "cipherparams": {
            "iv": "6087dab2f9fdbbfaddc31a909735c1e6"
        },
        "ciphertext": "5318b4d5bcd28de64ee5559e671353e16f075ecae9f99c7a79a38af5f869aa46",
        "kdf": "pbkdf2",
        "kdfparams": {
            "c": 262144,
            "dklen": 32,
            "prf": "hmac-sha256",
            "salt": "ae3cd4e7013836a3df6bd7241b12db061dbe2c6785853cce422d148a624ce0bd"
        },
        "mac": "517ead924a9d0dc3124507e3393d175ce3ff7c1e96529c6c555ce9e51205e9b2"
    },
    "id": "3198bc9c-6672-5ab3-d995-4942343ae5b6",
    "version": 3
}

PBKDF2_STEPS = {
    "Derived key": "f06d69cdc7da0faffb1008270bca38f5e31891a3a773950e6d0fea48a7188551",
    "MAC Body": "e31891a3a773950e6d0fea48a71885515318b4d5bcd28de64ee5559e671353e16f075ecae9f99c7a79a38af5f869aa46",
    "MAC": "517ead924a9d0dc3124507e3393d175ce3ff7c1e96529c6c555ce9e51205e9b2",
    "Cipher key": "f06d69cdc7da0faffb1008270bca38f5"
}

SCRYPT_FILE = {
    "crypto": {
        "cipher": "aes-128-ctr",
        "cipherparams": {
            "iv": "83dbcc02d8ccb40e466191a123791e0e"
        },
        "ciphertext": "d172bf743a674da9cdad04534d56926ef8358534d458fffccd4e6ad2fbde479c",
        "kdf": "scrypt",
        "kdfparams": {
            "dklen": 32,
            "n": 262144,
            "r": 1,
            "p": 8,
            "salt": "ab0c7876052600dd703518d6fc3fe8984592145b591fc8fb5c6d43190334ba19"
        },
        "mac": "2103ac29920d71da29f15d75b4a16dbe95cfd7ff8faea1056c33131d846e3097"
    },
    "id": "3198bc9c-6672-5ab3-d995-4942343ae5b6",
    "version": 3
}
