a = 0
b = 1
temp = 0
i = 0
n = 5
while i < n:
    temp = (a + b)
    a = b
    b = temp
    i = (i + 1)
print(b)