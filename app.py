"""Streamlit demo:  streamlit run app.py"""
import streamlit as st
from PIL import Image

from brain_rag.data import download_dataset, find_split_dir, list_images
from brain_rag.pipeline import BrainTumorRAG

st.set_page_config(page_title="Brain Tumour RAG", page_icon="🧠", layout="wide")
st.title("🧠 Brain Tumour Detection with RAG")
st.warning("Educational research prototype - not a medical device and not a diagnosis.")


@st.cache_resource(show_spinner="Loading models and index...")
def load_pipeline() -> BrainTumorRAG:
    return BrainTumorRAG()


@st.cache_data
def get_sample_images() -> dict[str, str]:
    try:
        root = download_dataset()
        test_dir = find_split_dir(root, "Testing")
        items = list_images(test_dir)
        samples = {}
        for path, label in items:
            if label not in samples:
                samples[label] = path
            if len(samples) == 4:
                break
        return samples
    except Exception:
        return {}


try:
    rag = load_pipeline()
except FileNotFoundError as e:
    st.error(f"{e}")
    st.stop()

samples = get_sample_images()
st.sidebar.header("Sample Scans")
sample_options = ["(Upload custom image)"] + [f"Sample: {k.capitalize()}" for k in samples.keys()]
selected_sample = st.sidebar.selectbox("Choose a sample MRI to test immediately:", sample_options)

file = st.file_uploader("Or upload your own brain MRI slice (jpg/png)", type=["jpg", "jpeg", "png"])

img = None
if file:
    img = Image.open(file).convert("RGB")
elif selected_sample != "(Upload custom image)":
    label_key = selected_sample.replace("Sample: ", "").lower()
    if label_key in samples:
        img = Image.open(samples[label_key]).convert("RGB")

if img:
    with st.spinner("Retrieving similar scans and knowledge..."):
        res = rag.analyze(img)

    left, right = st.columns([1, 2])
    left.image(img, caption="Query MRI", use_container_width=True)
    with right:
        label = res["predicted"].upper() + (" (uncertain)" if res["uncertain"] else "")
        st.metric("Predicted class", label, f"confidence {res['confidence']:.0%}")
        st.metric("Tumour probability", f"{res['tumor_probability']:.0%}")
        st.bar_chart(res["probs"])

    st.subheader("Most similar reference scans")
    cols = st.columns(len(res["neighbors"]))
    for col, n in zip(cols, res["neighbors"]):
        col.image(n["path"], caption=f"{n['label']} ({n['score']:.2f})", use_container_width=True)

    st.subheader("Grounded report")
    st.markdown(res["report"])
    with st.expander("Retrieved knowledge snippets"):
        for i, c in enumerate(res["knowledge"], 1):
            st.markdown(f"**[KB{i}]** `{c['id']}` (score {c['score']:.2f})\n\n{c['text']}")


if __name__ == "__main__":
    from streamlit.runtime.scriptrunner import get_script_run_ctx
    if get_script_run_ctx() is None:
        import sys
        from streamlit.web import cli as stcli
        sys.argv = ["streamlit", "run", __file__]
        sys.exit(stcli.main())

