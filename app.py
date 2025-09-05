import numpy as np
import cv2
import streamlit as st
from PIL import Image
import io
from io import BytesIO

st.title("Photo Studio")

#****************************FUNCTIONS ************************

#file upload
if "img" not in st.session_state:
    st.session_state.img = None
uploaded_file = st.file_uploader("Upload an image", type=['jpg','png','jpeg'])

# Only load into session state if not already loaded
if uploaded_file is not None and st.session_state.img is None:
    st.session_state.img = np.array(Image.open(uploaded_file))

# Always show the current working image
if st.session_state.img is not None:
    st.image(st.session_state.img, caption="Current Image", use_container_width=True)

def toGrayscale(img):
    if st.session_state.img is not None:
        gray_img = cv2.cvtColor(img, cv2.COLOR_RGB2GRAY)
        # Convert single-channel back to 3 channels
        gray_img_rgb = cv2.cvtColor(gray_img, cv2.COLOR_GRAY2RGB)
        st.session_state.img = gray_img_rgb   # ✅ Save 3-channel version
        show_img(st.session_state.img)
        return gray_img_rgb
    else:
        st.warning("Image not Found")
        return None


def rotate_img(img,angle):
    
    if img is not None:
        h,w=img.shape[:2]
        center=(w//2,h//2)
        Matrix=cv2.getRotationMatrix2D(center,angle,1.0)
        rotated_img=cv2.warpAffine(img,Matrix,(w,h))
        st.session_state.img = rotated_img  
        show_img(st.session_state.img)
        return rotated_img
        
    else:
        st.warning("Image not found")


def flip_img(img,f):
    flipped_img=cv2.flip(img,f)
    st.session_state.img=flipped_img
    show_img(st.session_state.img)
    return flipped_img


def apply_gauss_blur(img1,kernel=(3,3),sigma=0):
    blurred_img=cv2.GaussianBlur(img1,kernel,sigma)
    show_img(blurred_img)
    return blurred_img
    

def sharp_img(img1):

    sharpen_kernel=np.array([
        [0,-1,0],
        [-1,5,-1],
        [0,-1,0]
    ])
    sharpen_img=cv2.filter2D(img1,-1,sharpen_kernel)
    show_img(sharpen_img)
    return sharpen_img
    
    
def show_img(image):
    if image is not None:
        st.image(image, caption='image is shown',use_container_width=True)
    else:
        st.warning("Image not found!")

def resize_img(img,x,y):
        resized = cv2.resize(img, (x, y))
        st.session_state.img = resized  
        show_img(st.session_state.img)
        return resized


# def load_img():
#     if uploaded_file is not None and st.session_state.img is None:
#         st.session_state.img = np.array(Image.open(uploaded_file))
#         st.image(st.session_state.img, caption="Original Image", use_container_width=True)





#**************************** HANDLLING BUTTON 
button_choices = ["Grayscale","Blur", "Sharpening"]
cols = st.columns(3)
clicked_choice = None

for idx, choice in enumerate(button_choices):
    with cols[idx]:
        if st.button(choice, key=f"btn_{choice}"):
            clicked_choice = choice




# for resize rotate and flip
col1, col2, col3 = st.columns(3)

with col1:
    st.header("Resize")
    width = st.number_input("Enter Width", min_value=1, step=1, value=200, key="resize_width")
    height = st.number_input("Enter Height", min_value=1, step=1, value=200, key="resize_height")
    if st.button("Resize Image Now", key="resize_btn") :
        if st.session_state.img is not None:
            resize_img(st.session_state.img, width, height)
        else :
            st.warning("Select a imge first")

    

with col2:
    st.header("Rotate")
    angle=st.number_input("Enter the angle to rotate the image")
    if st.button("Rotate ", key="rotate_img") :
        if st.session_state.img is not None:
            rotate_img(st.session_state.img,angle)
        else :
            st.warning("Select a imge first")


with col3:
    st.header("FLip")
    flip_code = st.selectbox(
        "Flip Type", options=[0,1,-1],
        format_func=lambda x: {0:"Vertical",1:"Horizontal",-1:"Both"}[x],
        key="flip_select"
    )
    if st.button("Flip Image", key="flip_img") :
        if st.session_state.img is not None:
            flip_img(st.session_state.img,flip_code)
        else :
            st.warning("Select a imge first")








# ------------------ Match-Case to execute functions ------------------
if clicked_choice:
    if st.session_state.img is None:
        st.warning("Upload an image first!")
    else:
        match clicked_choice:
            case "Grayscale":
                toGrayscale(st.session_state.img)
            case "Blur":
                apply_gauss_blur(st.session_state.img)
            case "Sharpening":
                sharp_img(st.session_state.img)



#resize

# ------------------ Save Image ------------------

# button to download image


# ------------------ Save / Download Image ------------------
if st.session_state.img is not None:
    filename = st.text_input("Enter filename to save", value="output.jpg")
    img_pil = Image.fromarray(st.session_state.img)
    if img_pil.mode != "RGB":
        img_pil = img_pil.convert("RGB")
    buf = BytesIO()
    img_pil.save(buf, format="JPEG")
    byte_im = buf.getvalue()
    
    # Always show download button
    st.download_button(
        "Download Image",
        data=byte_im,
        file_name=filename,
        mime="image/jpeg"
    )
