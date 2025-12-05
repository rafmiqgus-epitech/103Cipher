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
        flag = int(argv[3])
        if flag != 0 and flag != 1:
            sys.stderr.write(VALUE_ERROR)
            sys.exit(84)
    except ValueError:
        sys.stderr.write(VALUE_ERROR)
        sys.exit(84)
    
    return message, key, flag

def determine_key_matrix_size(key):
    return max(1, math.ceil(math.sqrt(len(key))))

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

def det(m: list[list[float]]):
    n = len(m)
    if n == 0 or any(len(row) != n for row in m):
        raise ValueError("matrix must be non-empty and square")

    mat = [list(map(float, row)) for row in m]
    det_sign = 1.0

    for i in range(n):
        pivot_row = max(range(i, n), key=lambda r: abs(mat[r][i]))
        if abs(mat[pivot_row][i]) < 1e-9:
            return 0.0
        if pivot_row != i:
            mat[i], mat[pivot_row] = mat[pivot_row], mat[i]
            det_sign *= -1

        pivot = mat[i][i]
        for j in range(i + 1, n):
            factor = mat[j][i] / pivot
            for k in range(i, n):
                mat[j][k] -= factor * mat[i][k]

    diag_prod = 1.0
    for i in range(n):
        diag_prod *= mat[i][i]
    return det_sign * diag_prod

def inverse(m: list[list[float]]):
    n = len(m)
    if n == 0 or any(len(row) != n for row in m):
        raise ValueError("matrix must be non-empty and square")

    # build augmented matrix [m | I]
    aug = [list(map(float, row)) + [0.0] * n for row in m]
    for i in range(n):
        aug[i][n + i] = 1.0

    for col in range(n):
        pivot_row = max(range(col, n), key=lambda r: abs(aug[r][col]))
        if abs(aug[pivot_row][col]) < 1e-9:
            raise ValueError("singular key")
        if pivot_row != col:
            aug[col], aug[pivot_row] = aug[pivot_row], aug[col]

        pivot = aug[col][col]
        aug[col] = [val / pivot for val in aug[col]]

        for r in range(n):
            if r == col:
                continue
            factor = aug[r][col]
            aug[r] = [aug[r][c] - factor * aug[col][c] for c in range(2 * n)]

    return [row[n:] for row in aug]

def print_decrypted(matrix: list[list[int]]):
    chars = []
    for row in matrix:
        for val in row:
            if val != 0:
                chars.append(chr(round(val)))
    print("".join(chars))

def main():
    try:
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
            print_key(message_matrix)
            inv_key_matrix = inverse(key_matrix)
            print_key(inv_key_matrix)
            result = matrix_mul(message_matrix, inv_key_matrix, matrix_size)
    except Exception as err:
        sys.stderr.write(f"Error : {err}\n")
        sys.exit(84)
    sys.exit(0)

if __name__ == "__main__":
    main()
