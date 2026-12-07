import secrets


class DataGenerator:
    def __init__(self, message_size: int):
        self.message_size = message_size

    def generate(self, count: int) -> tuple[list[bytes], list[bytes]]:
        messages = []
        modified_messages = []

        for _ in range(count):
            message = secrets.token_bytes(self.message_size)
            byte_index, bit_index = divmod(secrets.randbelow(self.message_size * 8), 8)
            modified = bytearray(message)
            modified[byte_index] ^= 1 << bit_index
            messages.append(message)
            modified_messages.append(bytes(modified))

        return messages, modified_messages
