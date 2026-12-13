import heapq
from collections import Counter


class Node:

  def __init__(self, char, freq):
    self.char = char
    self.freq = freq
    self.left = None
    self.right = None

  # Required for heapq to compare nodes by frequency
  def __lt__(self, other):
    return self.freq < other.freq


def build_huffman_tree(text):
  # 1. Count character frequencies
  frequencies = Counter(text)
  heap = [Node(char, freq) for char, freq in frequencies.items()]
  heapq.heapify(heap)

  # Edge case: string with only one unique character
  if len(heap) == 1:
    node = heapq.heappop(heap)
    root = Node(None, node.freq)
    root.left = node
    return root

  # 2. Merge the two lowest-frequency nodes until one root remains
  while len(heap) > 1:
    left = heapq.heappop(heap)
    right = heapq.heappop(heap)

    merged = Node(None, left.freq + right.freq)
    merged.left = left
    merged.right = right

    heapq.heappush(heap, merged)

  return heap[0]


def generate_codes(node, current_code="", codes=None):
  if codes is None:
    codes = {}
  if node is None:
    return codes

  # Leaf node contains a character
  if node.char is not None:
    codes[node.char] = current_code
    return codes

  # Traverse left ('0') and right ('1')
  generate_codes(node.left, current_code + "0", codes)
  generate_codes(node.right, current_code + "1", codes)
  return codes


def huffman_encode(text):
  if not text:
    return "", None
  root = build_huffman_tree(text)
  codes = generate_codes(root)
  encoded_text = "".join(codes[char] for char in text)
  return encoded_text, root


def huffman_decode(encoded_text, root):
  if not encoded_text or not root:
    return ""

  decoded_chars = []
  current = root

  for bit in encoded_text:
    current = current.left if bit == "0" else current.right

    # Reached a leaf node
    if current.char is not None:
      decoded_chars.append(current.char)
      current = root

  return "".join(decoded_chars)


# --- Example Usage ---
if __name__ == "__main__":
  sample_text = "huffman coding in python"
  encoded, tree = huffman_encode(sample_text)
  decoded = huffman_decode(encoded, tree)

  print(f"Original: {sample_text}")
  print(f"Encoded:  {encoded}")
  print(f"Decoded:  {decoded}")

