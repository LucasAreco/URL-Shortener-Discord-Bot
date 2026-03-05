class Base62Codec:
    def __init__(self, alphabet: str):
        self.__alphabet = alphabet

    def encode(self, number: int) -> str:
        number_encoded = []
        quotient = number

        if number == 0:
            return self.__alphabet[0]

        while quotient != 0:
            result, reminder = divmod(quotient, 62)
            number_encoded.append(self.__alphabet[reminder])
            quotient = result

        number_encoded.reverse()
        return "".join(number_encoded)
    
    def decode(self, string: str) -> int:
        dividend = 0
        for letter in string:
            pos = self.__alphabet.index(letter)
            dividend = (62 * dividend) + pos

        return dividend
    
