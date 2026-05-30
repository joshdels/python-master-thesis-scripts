import os
import pandas as pd
from pyalex import Works
from dotenv import load_dotenv

load_dotenv()

print("🔎 OpenAlex module loaded.")


# ---------------- ABSTRACT RECONSTRUCTOR ----------------
def reconstruct_abstract(inverted_index):
    try:
        if not inverted_index:
            return None

        words = []
        for word, positions in inverted_index.items():
            for pos in positions:
                words.append((pos, word))

        words.sort()
        return " ".join(word for _, word in words)

    except Exception as e:
        print(f"⚠️ Abstract parsing error: {e}")
        return None


# ---------------- MAIN FUNCTION ----------------
def fetch_openalex_papers(
    query_text,
    start_year=2015,
    per_page=100,
    output_csv="openalex_results.csv",
):
    """
    Fetch OpenAlex papers with full metadata extraction
    """

    try:
        print(f"🔎 Searching OpenAlex for: {query_text} (from {start_year})")

        query = Works().search(query_text).filter(publication_year=f">{start_year}")

        results = []

        # ---------------- FETCH DATA ----------------
        try:
            for page in query.paginate(per_page=per_page):
                results.extend(page)

        except Exception as e:
            print(f"❌ API pagination error: {e}")
            return pd.DataFrame()

        # 📊 RAW COUNT
        raw_count = len(results)
        print(f"📊 Total raw papers found: {raw_count}")

        # ---------------- CLEANING ----------------
        cleaned_papers = []

        for idx, paper in enumerate(results, start=1):
            try:
                location = paper.get("primary_location") or {}
                source = location.get("source") or {}

                journal_name = source.get("display_name", "Unknown Source")

                # 🏢 Publisher
                publisher = (
                    source.get("host_organization_name")
                    or "Unknown Publisher"
                )

                # 👤 Authors
                authors = []
                for authorship in paper.get("authorships", []):
                    author_name = authorship.get("author", {}).get("display_name")
                    if author_name:
                        authors.append(author_name)

                # 🌍 Countries
                countries = set()
                for authorship in paper.get("authorships", []):
                    for institution in authorship.get("institutions", []):
                        country_code = institution.get("country_code")
                        if country_code:
                            countries.add(country_code)

                # 📄 Abstract
                abstract = reconstruct_abstract(
                    paper.get("abstract_inverted_index")
                )

                cleaned_papers.append(
                    {
                        "No": idx,
                        "Title": paper.get("title"),
                        "Year Published": paper.get("publication_year"),
                        "Publisher": publisher,
                        "Journal/Source": journal_name,
                        "Authors": "; ".join(authors),
                        "DOI": paper.get("doi"),
                        "Abstract": abstract,
                        "Total Citations": paper.get("cited_by_count"),
                        "Is Open Access": paper.get("open_access", {}).get("is_oa"),
                        "Author Countries": ", ".join(sorted(countries)),
                        "OpenAlex URL": paper.get("id"),
                    }
                )

            except Exception as e:
                print(f"⚠️ Skipping paper due to error: {e}")
                continue

        # ---------------- DATAFRAME ----------------
        df = pd.DataFrame(cleaned_papers)

        cleaned_count = len(df)

        # 📊 SUMMARY
        print("\n================ SUMMARY ================")
        print(f"📚 Raw papers found: {raw_count}")
        print(f"✅ Cleaned papers: {cleaned_count}")
        print("=========================================\n")

        # ---------------- SAVE CSV ----------------
        try:
            df.to_csv(output_csv, index=False)
            print(f"💾 Saved CSV → {output_csv}")
        except Exception as e:
            print(f"❌ CSV save error: {e}")

        return df

    except Exception as e:
        print(f"❌ Fatal error in fetch_openalex_papers: {e}")
        return pd.DataFrame()


# ---------------- RUN EXAMPLE ----------------
df = fetch_openalex_papers(
    query_text='("GIS" OR "geospatial") AND (Philippines OR mountain OR watershed OR "water resources")',
    start_year=2015,
    output_csv="./results/philippines_mountain_evaluation.csv",
)

print(df[["No", "Title", "Year Published", "Total Citations"]].head(5))