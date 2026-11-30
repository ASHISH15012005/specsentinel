import os
import requests
import streamlit as st

st.set_page_config(page_title="SpecSentinel", page_icon="🛡️", layout="wide")
API_BASE = os.getenv("API_BASE_URL", "http://localhost:8000")

st.title("🛡️ SpecSentinel")
st.caption("Evidence-grounded API contract intelligence")
st.markdown("Compare two OpenAPI contracts, identify breaking changes, and review potentially affected services.")

left, right = st.columns(2)
with left:
    old_file = st.file_uploader("Previous OpenAPI specification", type=["yaml", "yml", "json"])
with right:
    new_file = st.file_uploader("Proposed OpenAPI specification", type=["yaml", "yml", "json"])

if st.button("Analyze API changes", type="primary", disabled=not (old_file and new_file)):
    with st.spinner("Comparing contracts and analyzing consumer impact..."):
        try:
            response = requests.post(
                f"{API_BASE}/analyze",
                files={
                    "old_spec": (old_file.name, old_file.getvalue(), old_file.type or "text/plain"),
                    "new_spec": (new_file.name, new_file.getvalue(), new_file.type or "text/plain")
                },
                timeout=120
            )
            response.raise_for_status()
            result = response.json()
            assessment = result["assessment"]
            c1, c2, c3 = st.columns(3)
            c1.metric("Overall risk", assessment["overall_risk"].upper())
            c2.metric("Detected changes", len(result["findings"]))
            c3.metric("Potential consumers", len(result["impacted_consumers"]))
            st.subheader("Executive assessment")
            st.write(assessment["executive_summary"])
            st.caption(f"Assessment engine: {assessment['generated_by']}")
            st.subheader("Contract findings")
            if result["findings"]:
                for finding in result["findings"]:
                    with st.expander(f"{finding['severity'].upper()} · {finding['location']} · {finding['category']}"):
                        st.write(finding["message"])
                        st.json(finding["evidence"])
            else:
                st.success("No breaking changes detected by the current rule set.")
            st.subheader("Retrieved API consumers")
            if result["impacted_consumers"]:
                st.dataframe(result["impacted_consumers"], use_container_width=True)
            else:
                st.info("No consumer records matched the detected changes.")
            st.subheader("Recommended release checks")
            for check in assessment["release_checks"]:
                st.markdown(f"- {check}")
            if assessment["assumptions"]:
                st.subheader("Assumptions")
                for assumption in assessment["assumptions"]:
                    st.markdown(f"- {assumption}")
            st.subheader("Evaluation")
            st.metric("Consumer evidence coverage", f"{result['evaluation']['evidence_coverage']:.0%}")
            st.caption("This is a basic validation signal, not a complete hallucination score.")
            st.download_button("Download analysis JSON", response.text, file_name="specsentinel-report.json", mime="application/json")
        except requests.RequestException as exc:
            st.error(f"Could not reach SpecSentinel API at {API_BASE}: {exc}")

st.divider()
st.caption("SpecSentinel is a decision-support prototype. Review detected changes and recommendations before release.")
