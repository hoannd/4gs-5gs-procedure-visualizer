import { usePreferences } from "./preferences";

const VI = {
  appName: "PSIM",
  skipToContent: "Tới nội dung chính",
  language: "Ngôn ngữ",
  theme: "Giao diện",
  themeSystem: "Theo máy",
  themeLight: "Sáng",
  themeDark: "Tối",
  mainPages: "Các phần chính",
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
  zoom: "Mức phóng",
  zoomWidth: "Vừa bề ngang",
  zoomActual: "Kích thước thật",
  zoomScreen: "Vừa cả màn hình",
  shortcuts: "Phím tắt",
  shortcutKeys:
    "Khi tiêu điểm ở hình vẽ hoặc danh sách: ↑ ↓ Home End chọn bước, ← → đổi màn hình, Enter vào message, Esc đóng, L đổi cách xem. Trên hình vẽ: + − phóng to và thu nhỏ, 0 vừa bề ngang, Ctrl và con lăn để phóng quanh con trỏ, kéo chuột để dời hình.",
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
  closePopup: "Đóng",
  popupWidth: "Bề ngang của khung message",
  aboutStep: "Về bước này",
  tabs: "Ba cách xem message",
  tabdecoded: "Decoded",
  tabhex: "Hex",
  tabspec: "Spec",
  noPacketTab: "Bước này không có gói đọc được",
  noSpecTab: "Chưa có entry cho message này",
  nothingToShow: "Bước này chưa có gói tin và chưa có entry trong catalog.",
  interfaceAndProtocol: "Giao diện",
  ends: "Hai đầu",
  nodes: "node trong trace",
  frame: "Frame",
  time: "Thời điểm",
  sinceStart: "từ gói đầu của procedure",
  methodpositional: "Message này được gán theo vị trí, không theo loại.",
  methodwindow: "Message này được gán theo khoảng thời gian, không theo loại.",
  methodtyped_weak: "Message này được gán theo loại, nhưng căn cứ còn yếu.",
  methodmanual: "Message này do người soạn gán bằng tay.",
  ieTree: "Cây IE",
  lowerLayers: "Tầng dưới",
  searchTree: "Tìm theo nhãn hoặc tên field",
  searchCount: "{} dòng khớp",
  markKeyIE: "IE cần chú ý",
  markMalformed: "Wireshark báo lỗi giải mã ở đây",
  markUnknown: "Dissector không đọc được tên của IE này",
  markCiphered: "Nội dung bị mã hoá",
  markMasked: "Định danh đã được thay",
  nearBytes: "Byte quanh node đang chọn",
  messageBytes: "Byte của message",
  dataSource: "Khối byte",
  chooseByte: "Bấm một byte để thấy nó thuộc field nào.",
  clause: "Clause",
  specNotReviewed: "Entry này chưa được đối chiếu với spec.",
  specWithoutIEs:
    "Bản sao này không kèm danh sách IE của spec. Message thật nằm ở tab Decoded và tab Hex.",
  specArchive: "Mở tài liệu ở 3GPP (cần Internet)",
  specWithoutValues:
    "Bảng này là cấu trúc theo spec. Giá trị thật của message nằm ở tab Decoded.",
  ieName: "Tên IE",
  presence: "Presence",
  presenceM: "Bắt buộc",
  presenceO: "Tuỳ chọn",
  presenceC: "Có điều kiện",
  ieType: "Kiểu",
  specIEI: "IEI",
  specFormat: "Format",
  specLength: "Độ dài",
  specIEId: "Mã IE",
  specCriticality: "Criticality",
  specIEType: "Loại IE",
  specInstance: "Instance",
  specJsonType: "Kiểu JSON",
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
  logIn: "Đăng nhập",
  logInAgain: "Đăng nhập lại",
  logOut: "Đăng xuất",
  loggedInAs: "Tên đăng nhập",
  loginTitle: "Cần đăng nhập",
  loginUnconfigured:
    "Máy chủ này đòi đăng nhập để xem, nhưng chưa có dịch vụ đăng nhập. Hãy báo người quản trị.",
  loginUnreachable:
    "Dịch vụ đăng nhập không trả lời. Kiểm tra mạng rồi thử lại.",
  loginRefused: "Lần đăng nhập này không thành công. Hãy đăng nhập lại.",
  loginExpired: "Phiên đăng nhập đã hết. Hãy đăng nhập lại để xem tiếp.",
  loginNoRole:
    "Tài khoản này chưa có vai nào trong PSIM. Hãy báo người quản trị, hoặc đăng xuất rồi dùng tài khoản khác.",
} as const;

export type Messages = Record<keyof typeof VI, string>;

const EN: Messages = {
  appName: "PSIM",
  skipToContent: "Skip to the main content",
  language: "Language",
  theme: "Theme",
  themeSystem: "System",
  themeLight: "Light",
  themeDark: "Dark",
  mainPages: "Main pages",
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
  zoom: "Zoom",
  zoomWidth: "Fit width",
  zoomActual: "Actual size",
  zoomScreen: "Fit screen",
  shortcuts: "Keyboard shortcuts",
  shortcutKeys:
    "When the focus is on the diagram or the list: ↑ ↓ Home End choose a step, ← → change the screen, Enter goes into the message, Esc closes it, L changes the view. On the diagram: + − zoom, 0 fits the width, Ctrl and the wheel zoom at the pointer, and the mouse drags the diagram.",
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
  closePopup: "Close",
  popupWidth: "Width of the message panel",
  aboutStep: "About this step",
  tabs: "Three views of the message",
  tabdecoded: "Decoded",
  tabhex: "Hex",
  tabspec: "Spec",
  noPacketTab: "This step has no packet to read",
  noSpecTab: "There is no entry for this message yet",
  nothingToShow: "This step has no packet yet, and no entry in the catalog.",
  interfaceAndProtocol: "Interface",
  ends: "Ends",
  nodes: "nodes in the trace",
  frame: "Frame",
  time: "Time",
  sinceStart: "after the first packet of the procedure",
  methodpositional:
    "This message was assigned by its position, not by its type.",
  methodwindow: "This message was assigned by its time, not by its type.",
  methodtyped_weak:
    "This message was assigned by its type, but the grounds are weak.",
  methodmanual: "A person assigned this message by hand.",
  ieTree: "Tree of IEs",
  lowerLayers: "Lower layers",
  searchTree: "Search labels and field names",
  searchCount: "{} matching row(s)",
  markKeyIE: "Important IE",
  markMalformed: "Wireshark reports a decoding error here",
  markUnknown: "The dissector does not know the name of this IE",
  markCiphered: "The content is ciphered",
  markMasked: "The identifier was replaced",
  nearBytes: "Bytes around the chosen node",
  messageBytes: "Bytes of the message",
  dataSource: "Block of bytes",
  chooseByte: "Choose a byte to see its field.",
  clause: "Clause",
  specNotReviewed: "Nobody has compared this entry with the spec yet.",
  specWithoutIEs:
    "This copy does not have the list of IEs from the spec. The real message is in the tabs Decoded and Hex.",
  specArchive: "Open the document at 3GPP (needs the Internet)",
  specWithoutValues:
    "This table is the structure in the spec. The values of this message are in the tab Decoded.",
  ieName: "IE",
  presence: "Presence",
  presenceM: "Mandatory",
  presenceO: "Optional",
  presenceC: "Conditional",
  ieType: "Type",
  specIEI: "IEI",
  specFormat: "Format",
  specLength: "Length",
  specIEId: "IE ID",
  specCriticality: "Criticality",
  specIEType: "IE type",
  specInstance: "Instance",
  specJsonType: "JSON type",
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
  logIn: "Log in",
  logInAgain: "Log in again",
  logOut: "Log out",
  loggedInAs: "Login name",
  loginTitle: "A login is necessary",
  loginUnconfigured:
    "This server asks for a login before you can read, but it has no login service yet. Tell the administrator.",
  loginUnreachable:
    "The login service gives no answer. Check the network and try again.",
  loginRefused: "This login was not successful. Log in again.",
  loginExpired: "Your login is over. Log in again to read more.",
  loginNoRole:
    "This account has no role in PSIM yet. Tell the administrator, or log out and use another account.",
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
