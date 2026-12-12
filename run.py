def arrange_words(text):
    words =  text.split()
    sorted_words =  sorted(words, key=lambda x: (len(x), x))
    return ' '.join(sorted_words)

arrange_words('laptop mobile and desktop are not exempt')
print("🚀mohit ~ arrange_words('laptop mobile and desktop are not exempt'):", arrange_words('laptop mobile and desktop are not exempt'))
