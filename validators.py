class NonPositiveNumberError(ValueError):
    pass

def parse_positive_float(text: str) -> float:
        correct_float = float(text.strip().replace(",", "."))
        if correct_float <= 0:
            raise NonPositiveNumberError()
        return correct_float