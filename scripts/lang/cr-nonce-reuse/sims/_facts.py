"""Counts quoted from a source, not simulated. A leading underscore: the checker does not run this file.

Bos, Halderman, Heninger, Moore, Naehrig, Wustrow, "Elliptic Curve Cryptography in Practice", section 4.4,
https://www.microsoft.com/en-us/research/wp-content/uploads/2013/11/734.pdf
"we found that 158 unique public keys had used the same signature nonces r value in more than one signature,
making it possible to compute these users' private keys." and "one address [...] appears to have stolen
bitcoins from 10 of these addresses."
"""
STUDY_YEAR = 2013
KEYS_WITH_REPEATED_R = 158
TAKEN_FROM = 10
