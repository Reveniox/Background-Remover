import streamlit as st
from rembg import remove
from PIL import Image
import io
from datetime import datetime

# Configure page
st.set_page_config(
    page_title="AI Photo Customization App",
    page_icon="🖼️",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Initialize session state for storing processed images
if 'processed_images' not in st.session_state:
    st.session_state.processed_images = []

def save_processed_image(image, operation_type, original_filename=None):
    """Save processed image to session state"""
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    filename = f"{operation_type}_{timestamp}.png"
    
    img_bytes = io.BytesIO()
    image.save(img_bytes, format='PNG')
    img_bytes = img_bytes.getvalue()
    
    image_data = {
        'filename': filename,
        'image_bytes': img_bytes,
        'operation': operation_type,
        'timestamp': timestamp,
        'original_filename': original_filename
    }
    
    st.session_state.processed_images.append(image_data)

def remove_background_from_image(image):
    """Remove background from PIL image"""
    img_bytes = io.BytesIO()
    image.save(img_bytes, format='PNG')
    img_bytes = img_bytes.getvalue()
    output_data = remove(img_bytes)
    return Image.open(io.BytesIO(output_data))

def main():
    st.sidebar.title("🖼️ AI Photo Customization")
    pages = ["🏠 Home", "✨ Customization", "💾 Save Gallery"]
    selected_page = st.sidebar.selectbox("Navigate to:", pages)

    if selected_page == "🏠 Home":
        show_home_page()
    elif selected_page == "✨ Customization":
        show_customization_page()
    elif selected_page == "💾 Save Gallery":
        show_save_page()

def show_home_page():
    st.title("🖼️ Welcome to AI Photo Customization App")
    st.markdown("""
    ## How to Use This App
    - Upload one or multiple images
    - Remove backgrounds in bulk
    - Save and download your edits in the gallery
    """)

def show_customization_page():
    st.title("✨ Photo Customization Studio")
    col1, col2 = st.columns([1, 1])

    with col1:
        st.header("📤 Upload Your Images")
        uploaded_files = st.file_uploader(
            "Choose image files",
            type=['png', 'jpg', 'jpeg'],
            accept_multiple_files=True,
            help="Upload one or more photos (PNG, JPG, JPEG)"
        )

        if uploaded_files:
            st.subheader("Uploaded Images")
            cols = st.columns(3)
            for idx, uploaded_file in enumerate(uploaded_files):
                img = Image.open(uploaded_file)
                with cols[idx % 3]:
                    st.image(img, caption=uploaded_file.name, use_column_width=True)

    with col2:
        st.header("🛠️ Customization Options")

        if uploaded_files:
            st.subheader("🎭 Background Removal")
            if st.button("Remove Background from All", type="primary"):
                with st.spinner("Processing images..."):
                    for uploaded_file in uploaded_files:
                        try:
                            img = Image.open(uploaded_file)
                            result = remove_background_from_image(img)
                            save_processed_image(result, "background_removed", uploaded_file.name)
                        except Exception as e:
                            st.error(f"Error processing {uploaded_file.name}: {str(e)}")
                st.success("All images processed and saved to gallery!")

            st.divider()
            st.subheader("🎨 Edit Background")
            st.info("🚧 Coming soon!")

            st.divider()
            st.subheader("👔 Add Clothes")
            st.info("🚧 Coming soon!")
        else:
            st.info("👆 Please upload images to see customization options.")

def show_save_page():
    st.title("💾 Save Gallery")

    if not st.session_state.processed_images:
        st.info("🎨 No processed images yet. Visit the Customization page to start editing!")
        return

    st.write(f"**Total processed images:** {len(st.session_state.processed_images)}")

    col1, col2, col3 = st.columns([2, 2, 1])
    with col1:
        sort_option = st.selectbox("Sort by:", ["Newest First", "Oldest First", "Operation Type"])
    with col2:
        filter_option = st.selectbox("Filter by operation:", ["All", "background_removed"])
    with col3:
        if st.button("🗑️ Clear All", type="secondary"):
            st.session_state.processed_images = []
            st.rerun()

    sorted_images = st.session_state.processed_images.copy()
    if sort_option == "Newest First":
        sorted_images.sort(key=lambda x: x['timestamp'], reverse=True)
    elif sort_option == "Oldest First":
        sorted_images.sort(key=lambda x: x['timestamp'])
    elif sort_option == "Operation Type":
        sorted_images.sort(key=lambda x: x['operation'])

    if filter_option != "All":
        sorted_images = [img for img in sorted_images if img['operation'] == filter_option]

    if not sorted_images:
        st.info(f"No images found for filter: {filter_option}")
        return

    cols_per_row = 3
    for i in range(0, len(sorted_images), cols_per_row):
        cols = st.columns(cols_per_row)
        for j, col in enumerate(cols):
            if i + j < len(sorted_images):
                img_data = sorted_images[i + j]
                with col:
                    image = Image.open(io.BytesIO(img_data['image_bytes']))
                    st.image(image, use_column_width=True)
                    st.write(f"**{img_data['filename']}**")
                    st.write(f"Operation: {img_data['operation'].replace('_', ' ').title()}")
                    st.write(f"Time: {img_data['timestamp']}")

                    col_download, col_delete = st.columns(2)
                    with col_download:
                        st.download_button("💾 Download", data=img_data['image_bytes'], file_name=img_data['filename'], mime="image/png", key=f"download_{img_data['timestamp']}", use_container_width=True)
                    with col_delete:
                        if st.button("🗑️ Delete", key=f"delete_{img_data['timestamp']}", use_container_width=True):
                            st.session_state.processed_images.remove(img_data)
                            st.rerun()
                    st.divider()

if __name__ == "__main__":
    main()
