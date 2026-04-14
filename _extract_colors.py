from PIL import Image
img = Image.open('assets/logo.ico')
img.save('assets/logo_preview.png')
print('Size:', img.size, 'Mode:', img.mode)

# Extract top colors
pixels = list(img.getdata())
colors = {}
for p in pixels:
    if len(p) >= 4 and p[3] > 128:  # Skip transparent
        rgb = p[:3]
        colors[rgb] = colors.get(rgb, 0) + 1

top = sorted(colors.items(), key=lambda x: x[1], reverse=True)[:15]
print('Top colors (RGB):')
for c, count in top:
    hex_c = '#{:02x}{:02x}{:02x}'.format(*c)
    print(f'  {hex_c}  count={count}')
