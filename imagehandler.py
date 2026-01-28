import os
from os import listdir

def assembleGallery(gallName):
    imageNames = []
    for images in os.listdir(gallName):
        if (images.endswith(".png") or images.endswith(".jpg") or images.endswith(".jpeg")):
            imageNames.append(images)
    setAssembler = []
    subassem =[]
    for im in imageNames:
        subassem.append(im)
        if len(subassem) > 4:
            setAssembler.append(subassem)
            subassem = []
    if len(subassem) > 0:
        setAssembler.append(subassem)
    return setAssembler