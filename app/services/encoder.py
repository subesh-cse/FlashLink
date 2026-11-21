ALPHABET = "0123456789abcdefghijklmnopqrstuvwxyzABCDEFGHIJKLMNOPQRSTUVWXYZ"

def encode_base62(nums):
    if nums == 0:
        return ALPHABET[0]

    result = []
    temp = nums

    while(temp>0):
        index = temp % 62
        result.append(ALPHABET[index])
        temp = temp // 62

    result.reverse()
    return "".join(result)

