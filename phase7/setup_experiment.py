import json
import sys
from pathlib import Path
from datetime import datetime
from tqdm import tqdm

sys.path.append(str(Path(__file__).parent))
from utils import EmbeddingManager


def load_portfolios(filepath: Path):
    print(f"\nLoading portfolios from: {filepath}")
    with open(filepath, 'r', encoding='utf-8') as f:
        data = json.load(f)
    print(f"Loaded {len(data)} portfolios")
    return data


def create_searchable_text(portfolio: dict) -> str:
    texts = []
    
    basic_info = portfolio.get('basicInfo', {})
    if basic_info.get('name'):
        texts.append(f"이름: {basic_info['name']}")
    if basic_info.get('schoolName'):
        texts.append(f"학교: {basic_info['schoolName']}")
    if basic_info.get('major'):
        texts.append(f"전공: {basic_info['major']}")
    if basic_info.get('desiredPosition'):
        texts.append(f"희망직무: {basic_info['desiredPosition']}")
    
    for award in basic_info.get('awards', []):
        award_text = f"수상: {award.get('awardName', '')} - {award.get('achievement', '')}"
        if award.get('awardY'):
            award_text += f" ({award.get('awardY')}년)"
        texts.append(award_text)
    
    for cert in basic_info.get('certifications', []):
        cert_text = f"자격증: {cert.get('certificationName', '')}"
        if cert.get('issueY'):
            cert_text += f" ({cert.get('issueY')}년 취득)"
        texts.append(cert_text)
    
    for lang in basic_info.get('languages', []):
        lang_text = f"어학: {lang.get('testName', '')} {lang.get('score', '')}"
        if lang.get('issueY'):
            lang_text += f" ({lang.get('issueY')}년 취득)"
        texts.append(lang_text)
    
    for item in portfolio.get('portfolioItems', []):
        if item.get('title'):
            texts.append(f"제목: {item['title']}")
        if item.get('content'):
            texts.append(item['content'])
    
    return '\n\n'.join(texts)


def main():
    print("="*60)
    print("KURE 실험: 포트폴리오 임베딩 생성")
    print("="*60)
    
    base_dir = Path(__file__).parent.parent
    data_dir = base_dir / 'data'
    embeddings_dir = base_dir / 'embeddings'
    
    portfolios_file = data_dir / 'portfolios_labeled.json'
    output_file = embeddings_dir / 'portfolio_embeddings.pkl'
    
    portfolios = load_portfolios(portfolios_file)
    
    print("\nCreating searchable texts...")
    portfolio_ids = []
    searchable_texts = []
    
    for portfolio in tqdm(portfolios, desc="Processing portfolios"):
        portfolio_id = portfolio.get('userId', portfolio.get('_id', 'unknown'))
        searchable_text = create_searchable_text(portfolio)
        
        if searchable_text.strip():
            portfolio_ids.append(portfolio_id)
            searchable_texts.append(searchable_text)
    
    print(f"\nTotal portfolios with text: {len(searchable_texts)}")
    
    print("\nInitializing KURE-v1 model...")
    embedding_manager = EmbeddingManager()
    
    print("\nGenerating embeddings...")
    embeddings = embedding_manager.create_embeddings(
        searchable_texts,
        batch_size=32,
        show_progress=True
    )
    
    metadata = {
        'total_portfolios': len(portfolio_ids),
        'embedding_dimension': embeddings.shape[1],
        'created_at': datetime.now().isoformat(),
        'model': 'nlpai-lab/KURE-v1',
        'avg_text_length': sum(len(t) for t in searchable_texts) / len(searchable_texts)
    }
    
    print("\nSaving embeddings...")
    embedding_manager.save_embeddings(
        embeddings=embeddings,
        portfolio_ids=portfolio_ids,
        filepath=output_file,
        metadata=metadata
    )
    
    metadata_file = embeddings_dir / 'metadata.json'
    with open(metadata_file, 'w', encoding='utf-8') as f:
        json.dump(metadata, f, indent=2, ensure_ascii=False)
    
    print(f"\nMetadata saved: {metadata_file}")
    
    print("\n" + "="*60)
    print("임베딩 생성 완료!")
    print("="*60)
    print(f"Embeddings: {output_file}")
    print(f"Count: {len(portfolio_ids)}")
    print(f"Shape: {embeddings.shape}")
    print("="*60)


if __name__ == "__main__":
    main()
