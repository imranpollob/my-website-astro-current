"""Published AES-GCM test vectors, extracted by script from the fetched NIST file (not retyped).

NIST CAVP gcmtestvectors.zip (SHA-256 f9fc479e134cde2980b3bb7cddbcb567b2cd96fd753835243ed067699f26a023),
https://csrc.nist.gov/CSRC/media/Projects/Cryptographic-Algorithm-Validation-Program/documents/mac/gcmtestvectors.zip
"""

# gcmEncryptExtIV256.rsp, Keylen 256, IVlen 96, PTlen 128, AADlen 160, Count 0
GCM_OK = {'AAD': '794a14ccd178c8ebfd1379dc704c5e208f9d8424', 'CT': 'cc66bee423e3fcd4c0865715e9586696', 'IV': '0b459724904e010a46901cf3', 'Key': '83688deb4af8007f9b713b47cfa6c73e35ea7a3aa4ecdb414dded03bf7a0fd3a', 'PT': '33d893a2114ce06fc15d55e454cf90c3', 'Tag': '0fb291bd3dba94a1dfd8b286cfb97ac5'}

# gcmDecrypt256.rsp, Keylen 256, IVlen 96, PTlen 128, AADlen 160, Count 4
GCM_BAD = {'AAD': '10980f54fdbd18e49a48cf74ecbbb7e9d22083a3', 'CT': '2c24ef09b6a01b5f200c59284316fa56', 'IV': '4bf5a7c50201a6586b1dcdb5', 'Key': '041ef9cd359ac65b7937dcee46778d19dc32a312c81edc15dbc8918df75081f0', 'Tag': '36c2da827d58cdc8cd3faf0a335b1846'}

