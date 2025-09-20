from tronpy.keys import PrivateKey
from concurrent.futures import ProcessPoolExecutor
import asyncio

# The similar letters
similar_char_map = {
    'a': ['a', 'A', '4'],     'b': ['b', 'B'],     'c': ['c', 'C'],     'd': ['d', 'D'],
    'e': ['e', 'E', '3'],     'f': ['f', 'F'],     'g': ['g', 'G'],     'h': ['h', 'H'],
    'i': ['i', 'I', '1'],     'j': ['j', 'J'],     'k': ['k', 'K'],     'l': ['l', 'L', '1'],
    'm': ['m', 'M'],          'n': ['n', 'N'],     'o': ['o', 'O', '0'],'p': ['p', 'P'],
    'q': ['q', 'Q'],          'r': ['r', 'R'],     's': ['s', 'S', '5'],'t': ['t', 'T'],
    'u': ['u', 'U'],          'v': ['v', 'V'],     'w': ['w', 'W'],     'x': ['x', 'X'],
    'y': ['y', 'Y'],          'z': ['z', 'Z'],     '0': ['0', 'O'],     '1': ['1', 'l', 'I'],
    '2': ['2'],               '3': ['3', 'e'],     '4': ['4'],     '5': ['5', 's'],
    '6': ['6'],               '7': ['7'],          '8': ['8'],          '9': ['9'],
}

def generate_variants(word: str):
    variants = ['']
    for char in word:
        replacements = similar_char_map.get(char, [char])
        variants = [prefix + r for prefix in variants for r in replacements]
    return variants

def generate_wallet_ending_with(word: str, variant_set):
    attempts = 0
    while True:
        priv_key = PrivateKey.random()
        address = priv_key.public_key.to_base58check_address()
        attempts += 1
        if address[-len(word):] in variant_set:
            return str(priv_key), address, attempts

async def find_wallet(word: str, num_processes: int = 8):
    variant_set = set(generate_variants(word))
    total_attempts = 0

    with ProcessPoolExecutor(max_workers=num_processes) as executor:
        loop = asyncio.get_running_loop()
        tasks = [
            loop.run_in_executor(executor, generate_wallet_ending_with, word, variant_set)
            for _ in range(num_processes)
        ]

        while tasks:
            done, pending = await asyncio.wait(tasks, return_when=asyncio.FIRST_COMPLETED)
            for fut in done:
                priv_key, address, attempts = fut.result()
                total_attempts += attempts
                print(f"\n✅ Find address: {address}")
                print(f"🔑 Private key: {priv_key}")
                print(f"🔁 How many tries: {total_attempts}")
                # Cancel the last tasks
                for p in pending:
                    p.cancel()
                return priv_key, address

if __name__ == "__main__":
    word = input("Write the end of address: ").lower()
    print("🔍 Process started, please wait...\n")
    asyncio.run(find_wallet(word, num_processes=12))
