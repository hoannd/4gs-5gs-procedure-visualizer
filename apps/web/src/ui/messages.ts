import { usePreferences } from "./preferences";

const VI = {
  appName: "PSIM",
  skipToContent: "Tới nội dung chính",
  language: "Ngôn ngữ",
  theme: "Giao diện",
  themeSystem: "Theo máy",
  themeLight: "Sáng",
  themeDark: "Tối",
  generations: "Thế hệ mạng",
  loading: "Đang tải…",
  homeTitle: "Mười một tình huống của một UE",
  noScenarios: "Bản xuất bản này chưa có scenario nào.",
  noVariants: "Chưa có biến thể cho thế hệ này.",
  caseNumber: "Case",
  notFoundTitle: "Không tìm thấy trang này",
  notFoundText: "Biến thể hoặc màn hình trong link không có, hoặc đã bị bỏ.",
  backHome: "Về trang đầu",
  screens: "Màn hình",
  steps: "Các bước",
  before: "Trước",
  after: "Sau",
  specReferences: "Nguồn trong spec",
  noEvidence:
    "Biến thể này chưa có trace. Nội dung bên dưới là theo spec, chưa có gói tin.",
  evidence: "Bằng chứng",
  optional: "tuỳ chọn",
  keyIEs: "IE cần chú ý",
  expected: "Giá trị mong đợi",
  step: "bước",
  stateBOUND: "Có gói",
  stateBOUND_MULTI: "Có nhiều gói",
  stateCIPHERED: "Có gói, không đọc được",
  stateNO_PACKET: "Không có gói",
  notObservable: "Giao diện này không nằm trong trace",
  partlyDecoded: "Chỉ giải mã được một phần",
  viewForm: "Cách xem",
  viewDiagram: "Hình vẽ",
  viewList: "Danh sách",
  lifelines: "Lifeline",
  showAll: "Hiện tất cả",
  hiddenNode: "{} đang ẩn",
  hiddenSteps: "{} bước đang ẩn",
  timerStart: "bắt đầu",
  timerStop: "dừng",
  timerExpire: "hết hạn",
  tunnelEstablished: "đã thiết lập",
  tunnelModified: "đã sửa đổi",
  tunnelReleased: "đã giải phóng",
  tunnelBuffering: "đang giữ dữ liệu",
  closeStep: "Bỏ chọn bước",
  noticeStepGone: "Bước trong link không còn trong màn hình này.",
  noticeRevGone:
    "Bản nội dung trong link không mở được. Trang đang hiện bản hiện hành.",
  noticePackGone:
    "Bằng chứng trong link đã bị gỡ. Trang đang hiện bằng chứng mặc định.",
  noticePackSuperseded: "Bằng chứng này đã có bản mới hơn.",
  noticePackRaw:
    "Bằng chứng trong link chỉ mở được khi đăng nhập. Trang đang hiện bằng chứng đã ẩn danh, nếu có.",
  problemTitle: "Không mở được trang",
  problemUnreachable:
    "Không kết nối được tới máy chủ. Kiểm tra mạng rồi thử lại.",
  problemBroken: "Bản xuất bản bị hỏng. Không đọc được file:",
  problemNewer: "Đã có bản ứng dụng mới. Tải lại trang để dùng bản đó.",
  problemUnknown: "Ứng dụng gặp lỗi. Tải lại trang để thử lại.",
  reload: "Tải lại trang",
} as const;

type Messages = Record<keyof typeof VI, string>;

const EN: Messages = {
  appName: "PSIM",
  skipToContent: "Skip to the main content",
  language: "Language",
  theme: "Theme",
  themeSystem: "System",
  themeLight: "Light",
  themeDark: "Dark",
  generations: "Network generation",
  loading: "Loading…",
  homeTitle: "Eleven situations of one UE",
  noScenarios: "This publication has no scenario yet.",
  noVariants: "There is no variant for this generation yet.",
  caseNumber: "Case",
  notFoundTitle: "This page does not exist",
  notFoundText:
    "The variant or the screen in the link does not exist, or it was removed.",
  backHome: "Go to the first page",
  screens: "Screens",
  steps: "Steps",
  before: "Before",
  after: "After",
  specReferences: "Source in the spec",
  noEvidence:
    "This variant has no trace yet. The content below comes from the spec, without packets.",
  evidence: "Evidence",
  optional: "optional",
  keyIEs: "Important IEs",
  expected: "Expected value",
  step: "step",
  stateBOUND: "Packet found",
  stateBOUND_MULTI: "Several packets found",
  stateCIPHERED: "Packet found, not readable",
  stateNO_PACKET: "No packet",
  notObservable: "This interface is not in the trace",
  partlyDecoded: "Only a part was decoded",
  viewForm: "View",
  viewDiagram: "Diagram",
  viewList: "List",
  lifelines: "Lifelines",
  showAll: "Show all",
  hiddenNode: "{} is hidden",
  hiddenSteps: "{} hidden step(s)",
  timerStart: "start",
  timerStop: "stop",
  timerExpire: "expired",
  tunnelEstablished: "established",
  tunnelModified: "modified",
  tunnelReleased: "released",
  tunnelBuffering: "data is buffered",
  closeStep: "Clear the chosen step",
  noticeStepGone: "The step in the link is no longer on this screen.",
  noticeRevGone:
    "The content version in the link cannot be opened. This page shows the current version.",
  noticePackGone:
    "The evidence in the link was removed. This page shows the default evidence.",
  noticePackSuperseded: "There is a newer version of this evidence.",
  noticePackRaw:
    "The evidence in the link needs a login. This page shows the pseudonymized evidence, if there is any.",
  problemTitle: "The page cannot be opened",
  problemUnreachable:
    "There is no connection to the server. Check the network, then try again.",
  problemBroken: "The publication is damaged. This file cannot be read:",
  problemNewer: "There is a new version of the application. Reload the page.",
  problemUnknown: "The application has an error. Reload the page to try again.",
  reload: "Reload the page",
};

export const LANGUAGES = { vi: "Tiếng Việt", en: "English" } as const;
export type Language = keyof typeof LANGUAGES;

const MESSAGES: Record<Language, Messages> = { vi: VI, en: EN };

/** Text of the content. It always has Vietnamese (SAD-PSIM-001, D.1.2). */
export interface ContentText {
  vi: string;
  [language: string]: string;
}

export interface Translation {
  messages: Messages;
  /** Text in the chosen language, or in Vietnamese if there is no other. */
  pickText: (text: ContentText) => string;
}

function createTranslation(language: Language): Translation {
  return {
    messages: MESSAGES[language],
    pickText: (text) => text[language] ?? text.vi,
  };
}

/** Each language has one object, so a component can keep what it computed. */
const TRANSLATIONS: Record<Language, Translation> = {
  vi: createTranslation("vi"),
  en: createTranslation("en"),
};

export function useTranslation(): Translation {
  return TRANSLATIONS[usePreferences((state) => state.language)];
}
