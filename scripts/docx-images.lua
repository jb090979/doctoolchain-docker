-- Embed raster images so DOCX readers do not need SVG support.
function Image(image)
    if FORMAT == 'docx' and image.src:lower():match('%.svg$') then
        local _, svg = pandoc.mediabag.fetch(image.src)
        local png = pandoc.pipe('rsvg-convert', {'--format=png'}, svg)
        local target = image.src .. '.png'
        pandoc.mediabag.insert(target, 'image/png', png)
        image.src = target
        return image
    end
end
