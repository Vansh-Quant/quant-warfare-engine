import os
import sys
import logging
import base64
from cryptography.hazmat.primitives.ciphers.aead import AESGCM
from cryptography.hazmat.primitives.kdf.pbkdf2 import PBKDF2HMAC
from cryptography.hazmat.primitives import hashes

logging.basicConfig(level=logging.INFO, format='%(asctime)s %(levelname)s %(message)s')
logger = logging.getLogger(__name__)

class EncryptedNotesCLI:
    def __init__(self, passphrase: str):
        self.passphrase = passphrase.encode()

    def encrypt_payload_string(self, plain_text: str) -> str:
        logger.info("Deriving cryptographic key matrix layers from input passphrase via PBKDF2...")
        # Auto-generate unique salt block vectors to guarantee token unpredictability
        salt = os.urandom(16)
        
        kdf = PBKDF2HMAC(
            algorithm=hashes.SHA256(),
            length=32,
            salt=salt,
            iterations=100000
        )
        symmetric_key = kdf.derive(self.passphrase)
        
        # Initialize authenticated AES-GCM primitives
        aes_gcm_cipher = AESGCM(symmetric_key)
        initialization_vector = os.urandom(12) # 96-bit allocation nonce
        
        ciphertext = aes_gcm_cipher.encrypt(initialization_vector, plain_text.encode(), None)
        
        # Package cryptographic assets systematically into a single base64 string block
        serialized_blob = salt + initialization_vector + ciphertext
        encoded_token = base64.b64encode(serialized_blob).decode('utf-8')
        return encoded_token

    def decrypt_token_string(self, encoded_token: str) -> str:
        logger.info("Parsing authenticated cryptographic token string execution block...")
        try:
            serialized_blob = base64.b64decode(encoded_token.encode('utf-8'))
            
            # Deconstruct tracking arrays exactly from layout slices
            salt = serialized_blob[:16]
            initialization_vector = serialized_blob[16:28]
            ciphertext = serialized_blob[28:]
            
            kdf = PBKDF2HMAC(
                algorithm=hashes.SHA256(),
                length=32,
                salt=salt,
                iterations=100000
            )
            symmetric_key = kdf.derive(self.passphrase)
            
            aes_gcm_cipher = AESGCM(symmetric_key)
            decrypted_bytes = aes_gcm_cipher.decrypt(initialization_vector, ciphertext, None)
            return decrypted_bytes.decode('utf-8')
        except Exception as crypto_err:
            logger.error(f"Decryption execution failure: Check integrity parameters or password keys. {crypto_err}")
            raise

if __name__ == "__main__":
    secret_strategy = "Core Arbitrage signal threshold model variable: alpha_const = 0.0412"
    user_key = "SovereignQuantAccessKey_2026"
    
    cli = EncryptedNotesCLI(passphrase=user_key)
    secure_token = cli.encrypt_payload_string(secret_strategy)
    print(f"\nSerialized Cryptographic Base64 Payload:\n{secure_token}\n")
    
    recovered_data = cli.decrypt_token_string(secure_token)
    print(f"Decrypted Asset Context Result Verification: {recovered_data}")