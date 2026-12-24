"""Published test vectors, extracted by script from the fetched documents (not retyped).

NIST CAVP gcmtestvectors.zip (SHA-256 f9fc479e134cde2980b3bb7cddbcb567b2cd96fd753835243ed067699f26a023),
https://csrc.nist.gov/CSRC/media/Projects/Cryptographic-Algorithm-Validation-Program/documents/mac/gcmtestvectors.zip
RFC 8439 section 2.8.2, https://www.rfc-editor.org/rfc/rfc8439.txt
NIST SP 800-38A section F.5.5, https://nvlpubs.nist.gov/nistpubs/Legacy/SP/nistspecialpublication800-38a.pdf
"""

# gcmEncryptExtIV256.rsp, Keylen 256, IVlen 96, PTlen 128, AADlen 160, Count 0
GCM_OK = {'AAD': '794a14ccd178c8ebfd1379dc704c5e208f9d8424', 'CT': 'cc66bee423e3fcd4c0865715e9586696', 'IV': '0b459724904e010a46901cf3', 'Key': '83688deb4af8007f9b713b47cfa6c73e35ea7a3aa4ecdb414dded03bf7a0fd3a', 'PT': '33d893a2114ce06fc15d55e454cf90c3', 'Tag': '0fb291bd3dba94a1dfd8b286cfb97ac5'}

# gcmDecrypt256.rsp, Keylen 256, IVlen 96, PTlen 128, AADlen 160, Count 4
GCM_BAD = {'AAD': '10980f54fdbd18e49a48cf74ecbbb7e9d22083a3', 'CT': '2c24ef09b6a01b5f200c59284316fa56', 'IV': '4bf5a7c50201a6586b1dcdb5', 'Key': '041ef9cd359ac65b7937dcee46778d19dc32a312c81edc15dbc8918df75081f0', 'Tag': '36c2da827d58cdc8cd3faf0a335b1846'}

# RFC 8439 section 2.8.2
CHACHA = {'PT': '4c616469657320616e642047656e746c656d656e206f662074686520636c617373206f66202739393a204966204920636f756c64206f6666657220796f75206f6e6c79206f6e652074697020666f7220746865206675747572652c2073756e73637265656e20776f756c642062652069742e', 'AAD': '50515253c0c1c2c3c4c5c6c7', 'Key': '808182838485868788898a8b8c8d8e8f909192939495969798999a9b9c9d9e9f', 'Nonce': '070000004041424344454647', 'CT': 'd31a8d34648e60db7b86afbc53ef7ec2a4aded51296e08fea9e2b5a736ee62d63dbea45e8ca9671282fafb69da92728b1a71de0a9e060b2905d6a5b67ecd3b3692ddbd7f2d778b8c9803aee328091b58fab324e4fad675945585808b4831d7bc3ff4def08e4b7a9de576d26586cec64b6116', 'Tag': '1ae10b594f09e26a7e902ecbd0600691'}

# SP 800-38A F.5.5 CTR-AES256
CTR = {'Key': '603deb1015ca71be2b73aef0857d77811f352c073b6108d72d9810a30914dff4', 'Counter': 'f0f1f2f3f4f5f6f7f8f9fafbfcfdfeff', 'PT': '6bc1bee22e409f96e93d7e117393172aae2d8a571e03ac9c9eb76fac45af8e5130c81c46a35ce411e5fbc1191a0a52eff69f2445df4f9b17ad2b417be66c3710', 'CT': '601ec313775789a5b7a7f504bbf3d228f443e3ca4d62b59aca84e990cacaf5c52b0930daa23de94ce87017ba2d84988ddfc9c58db67aada613c2dd08457941a6'}
