#!/usr/bin/env python3

import math
import sys

HELP_TEXT = """USAGE
    ./103cipher message key flag

DESCRIPTION
    message     a message, made of ASCII characters
    key         the encryption key, made of ASCII characters
    flag        0 for the message to be encrypted, 1 to be decrypted"""


USAGE_ERROR = "Usage: 103cipher message key flag \n"
VALUE_ERROR = "Error: The message and key must be strings, and the flag must be either 0 or 1\n"
LENGTH_ERROR = "Error: The key is too long, it must be equal or less than 9 characters."

def parse_args(argv):
    if len(argv) > 1 and argv[1] == "-h":
        print(HELP_TEXT)
        sys.exit(0)

    if len(argv) != 4:
        sys.stderr.write(USAGE_ERROR)
        sys.exit(84)

    try:
        message = str(argv[1])
        key = str(argv[2])
        if len(key) > 9:
            sys.stderr.write(LENGTH_ERROR)
            sys.exit(84)
        flag = int(argv[3])
        if flag != 0 and flag != 1:
            sys.stderr.write(VALUE_ERROR)
            sys.exit(84)
    except ValueError:
        sys.stderr.write(VALUE_ERROR)
        sys.exit(84)
    
    return message, key, flag

def determine_key_matrix_size(key):
    if len(key) == 1:
        return 1
    elif len(key) <= 4:
        return 2
    else:
        return 3

def string_to_ascii_arr(s: str, width: int):
      vals = [ord(c) for c in s]
      vals.extend([0] * (width - len(vals)))
      return vals[:width]

def message_to_matrix(message: str, width: int):
    return [string_to_ascii_arr(message[i:i+width], width)
        for i in range(0, len(message), width)]

def key_to_matrix(key: str, width: int):
    vals = [ord(c) for c in key] + [0] * (width * width - len(key))
    return [vals[i:i+width] for i in range(0, width * width, width)]

def crypted_message_to_matrix(message: str, width: int):
    values = [int(part) for part in message.split()] if message else []
    if len(values) % width != 0:
        values.extend([0] * (width - len(values) % width))
    return [values[i:i+width] for i in range(0, len(values), width)]

def matrix_mul(a: list[list[int]],b: list[list[int]], matrix_size: int):
    rows, cols = len(a), len(b[0])
    result = [[0] * cols for _ in range(rows)]
    for i in range(rows):
        for j in range(cols):
            result[i][j] = sum(a[i][t] * b[t][j] for t in range(matrix_size))
    return result

def print_encrypted(matrix: list[list[int]]):
    flat_values = [str(val) for row in matrix for val in row]
    print(" ".join(flat_values))

def print_key(matrix: list[list[int]]):
    print("Key matrix:")
    for row in matrix:
        print(" ".join(str(val) for val in row))
    print()

def det(m):
      n = len(m)
      if n == 1:
          return m[0][0]
      if n == 2:
          return m[0][0]*m[1][1] - m[0][1]*m[1][0]
      return (
          m[0][0]*(m[1][1]*m[2][2] - m[1][2]*m[2][1])
        - m[0][1]*(m[1][0]*m[2][2] - m[1][2]*m[2][0])
        + m[0][2]*(m[1][0]*m[2][1] - m[1][1]*m[2][0])
      )

def inverse(m):
      n = len(m)
      d = det(m)
      if d == 0:
          raise ValueError("singular key")
      if n == 1:
          return [[1 / d]]
      if n == 2:
          return [[ m[1][1]/d, -m[0][1]/d],
                  [-m[1][0]/d,  m[0][0]/d]]
      cof = [
          [ m[1][1]*m[2][2]-m[1][2]*m[2][1], -(m[1][0]*m[2][2]-m[1][2]*m[2][0]),  m[1][0]*m[2][1]-m[1][1]*m[2][0] ],
          [ -(m[0][1]*m[2][2]-m[0][2]*m[2][1]), m[0][0]*m[2][2]-m[0][2]*m[2][0], -(m[0][0]*m[2][1]-m[0][1]*m[2][0]) ],
          [ m[0][1]*m[1][2]-m[0][2]*m[1][1], -(m[0][0]*m[1][2]-m[0][2]*m[1][0]), m[0][0]*m[1][1]-m[0][1]*m[1][0] ],
      ]
      adj = [list(row) for row in zip(*cof)]
      return [[val / d for val in row] for row in adj]

def print_decrypted(matrix: list[list[int]]):
    chars = []
    for row in matrix:
        for val in row:
            if val != 0:
                chars.append(chr(round(val)))
    print("".join(chars))

def main():
    message, key, flag = parse_args(sys.argv)
    matrix_size = determine_key_matrix_size(key)
    key_matrix = key_to_matrix(key, matrix_size)
    if flag == 0:
        print_key(key_matrix)
        message_matrix = message_to_matrix(message, matrix_size)
        result = matrix_mul(message_matrix, key_matrix, matrix_size)
        print_encrypted(result)
    else:
        message_matrix = crypted_message_to_matrix(message, matrix_size)
        inv_key_matrix = inverse(key_matrix)
        print_key(inv_key_matrix)
        result = matrix_mul(message_matrix, inv_key_matrix, matrix_size)
        print_decrypted(result)
    sys.exit(0)

if __name__ == "__main__":
    main()
