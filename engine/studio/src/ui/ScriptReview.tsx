// Полный сценарий для согласования до производства; визуальная проба не является одобрением текста.
import {Fragment} from 'react';
import {api} from '../api';
import {useLoad} from './useLoad';

export function ScriptReview({videoId}:{videoId:string}) {
  const {data,error}=useLoad(()=>api.reelPackage(videoId),[videoId]);
  const s=data?.script;
  if(error) return <p className="small status-fail">Не удалось загрузить сценарий: {error}</p>;
  if(!s) return null;
  return <section className="script-review">
    <p className="small"><strong>Сценарий и визуальная проба.</strong> Статус текста: {s.status}. Текущая видеопроба показана ниже рядом с референсом.</p>
    {data?.visual_review&&<details>
      <summary><strong>{data.visual_review.title}</strong></summary>
      <article className="script-review-text">
        <p>{data.visual_review.summary}</p>
        <ul>{data.visual_review.points.map((point,i)=><li key={i}>{point}</li>)}</ul>
        <p>{data.visual_review.limitation}</p>
        {data.visual_review.next_hook&&<><h3>Вариант хука для следующей записи</h3><p>{data.visual_review.next_hook}</p><p className="small muted">Этот текст не озвучен и не подменяет текущую запись.</p></>}
      </article>
    </details>}
    <details>
      <summary><strong>Читать полный сценарий</strong> <span className="small muted">— {s.status}</span></summary>
      <article className="script-review-text">
        <h3>{s.title}</h3>
        {s.sections.map((section,i)=><section key={i}>
          <h3>{section.title}</h3>
          {section.paragraphs.map((p,j)=><p key={j}>{p.split(/(\[S\d+\])/).map((part,k)=>{
            const source=s.sources.find(x=>`[${x.id}]`===part);
            return source?<a key={k} href={source.url} target="_blank" rel="noreferrer" title={source.title}>{part}</a>:<Fragment key={k}>{part}</Fragment>;
          })}</p>)}
        </section>)}
        <h3>Источники</h3>
        <ul>{s.sources.map((source,i)=><li key={i}><a href={source.url} target="_blank" rel="noreferrer">{source.id}: {source.title}</a></li>)}</ul>
        <p className="small muted">Правки к сценарию и визуальной пробе можно передать в чате.</p>
      </article>
    </details>
  </section>;
}
