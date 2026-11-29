import { ArrowRight, Leaf, ShieldAlert } from "lucide-react";
import { CARE_DISCLAIMER } from "../legal/terms";

interface TermsScreenProps {
  onAccept: () => void;
}

export function TermsScreen({ onAccept }: TermsScreenProps) {
  return (
    <div className="app-shell flex h-full flex-col overflow-hidden text-ink">
      <div className="min-h-0 flex-1 overflow-y-auto overscroll-contain px-6">
        <div className="safe-top mx-auto flex min-h-full w-full max-w-md flex-col">
          <div className="flex items-center gap-2 pt-1">
            <span className="flex h-9 w-9 items-center justify-center rounded-full bg-accent-soft text-accent">
              <Leaf
                aria-hidden="true"
                className="h-[18px] w-[18px]"
                strokeWidth={1.6}
              />
            </span>
            <span className="text-[11px] font-semibold tracking-[0.16em] text-accent-ink uppercase">
              Botanix AI
            </span>
          </div>

          <h1 className="mt-5 font-serif text-[34px] leading-[1.02] font-semibold tracking-[-0.02em] text-ink">
            Условия использования
          </h1>
          <p className="mt-3 text-[12.5px] leading-relaxed text-muted">
            Коротко о том, как работает приложение и чего ждать от ответов
            нейросети.
          </p>

          <div className="mt-5 rounded-[26px] border border-line bg-surface p-5 shadow-card">
            <div className="flex items-center gap-2">
              <ShieldAlert
                className="h-[18px] w-[18px] shrink-0 text-accent"
                strokeWidth={1.7}
              />
              <h2 className="text-[13px] font-semibold text-ink">
                Важно знать
              </h2>
            </div>

            <ul className="mt-3 space-y-2.5 text-[11.5px] leading-relaxed text-muted">
              <li className="flex gap-2">
                <span
                  aria-hidden="true"
                  className="mt-[7px] h-1 w-1 shrink-0 rounded-full bg-accent"
                />
                <span>
                  Botanix AI использует нейросети. Ответы могут содержать
                  неточности, вымышленные сведения (галлюцинации) и ошибки в
                  определении вида, уходе или токсичности растений.
                </span>
              </li>
              <li className="flex gap-2">
                <span
                  aria-hidden="true"
                  className="mt-[7px] h-1 w-1 shrink-0 rounded-full bg-accent"
                />
                <span>{CARE_DISCLAIMER}</span>
              </li>
              <li className="flex gap-2">
                <span
                  aria-hidden="true"
                  className="mt-[7px] h-1 w-1 shrink-0 rounded-full bg-accent"
                />
                <span>
                  Не используйте приложение для самодиагностики и не пробуйте
                  растения на съедобность, если не уверены в виде.
                </span>
              </li>
              <li className="flex gap-2">
                <span
                  aria-hidden="true"
                  className="mt-[7px] h-1 w-1 shrink-0 rounded-full bg-accent"
                />
                <span>
                  Фотографии обрабатываются для распознавания, в том числе
                  через API PlantNet. Не отправляйте снимки, которые не хотите
                  обрабатывать.
                </span>
              </li>
            </ul>
          </div>

          <div className="safe-bottom mt-auto pt-6">
            <button
              type="button"
              onClick={onAccept}
              className="flex h-[54px] w-full items-center justify-center gap-2 rounded-full bg-primary text-[15px] font-semibold text-primary-ink shadow-float transition duration-200 active:scale-[0.985]"
            >
              Принимаю и продолжаю
              <ArrowRight className="h-[18px] w-[18px]" strokeWidth={2} />
            </button>
            <p className="mt-3 text-center text-[10px] leading-relaxed text-muted">
              Продолжая, вы принимаете эти условия. Правила также доступны в
              разделе «Информация» в боте.
            </p>
          </div>
        </div>
      </div>
    </div>
  );
}
