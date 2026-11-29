export const TERMS_STORAGE_KEY = "botanix-terms-accepted-v1";

export const CARE_DISCLAIMER =
  "Советы по уходу и токсичности носят справочный характер " +
  "и не заменяют консультацию специалиста.";

export const PLANTNET_ATTRIBUTION =
  "Изображение распознано с помощью API PlantNet.";

export function hasAcceptedTerms(): boolean {
  try {
    return window.localStorage.getItem(TERMS_STORAGE_KEY) === "1";
  } catch {
    return false;
  }
}

export function acceptTerms(): void {
  try {
    window.localStorage.setItem(TERMS_STORAGE_KEY, "1");
  } catch {
  }
}
