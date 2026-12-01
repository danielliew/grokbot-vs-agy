# Badge codes

`normalize_badge(raw) -> str` keeps digits and prints them as `AAA-BBB-CCCC`.

- Collect digits from `raw` and ignore every other character.
- If that string has length 11 and starts with `9`, drop the leading `9`. That is the batch prefix.
- A 10-digit string that already starts with `9` stays intact. Do not drop that `9`.
- Any other length is an error. Raise `ValueError`.
- Format the 10 digits as `AAA-BBB-CCCC`.

Worked examples:

- `"9 123 456 7890"` is 11 digits and becomes `"123-456-7890"`.
- `"912-345-6789"` is already 10 digits and stays `"912-345-6789"`.
