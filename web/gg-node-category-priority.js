// 适配自 ComfyUI-GuliNodes 的分类置顶实现，独立安装亦可使用。
import { app } from "../../scripts/app.js";

const SETTING = "GuliPoses.pinNodeCategory";
const SIDEBAR = "#node-search-category-sidebar";
const CATEGORY = '[role="treeitem"][data-testid="category-GuliPoses"], [role="treeitem"][data-testid$="/GuliPoses"]';
const SIBLING = '[role="treeitem"][data-testid="category-GuliNodes"], [role="treeitem"][data-testid$="/GuliNodes"]';
const positions = new Map();
let enabled = true;
let observer = null;
let frame = 0;

function restorePositions() {
    for (const [container, { entry, marker }] of positions) {
        if (marker.parentNode === container && entry.parentNode === container) {
            container.insertBefore(entry, marker);
        }
        marker.remove();
    }
    positions.clear();
}

function pinCategories() {
    frame = 0;
    if (!enabled) return;
    // 只调整添加节点窗口的非虚拟分类树；不动节点库虚拟列表、搜索结果及节点数据。
    for (const [container, record] of positions) {
        if (!container.isConnected || record.entry.parentNode !== container) {
            record.marker.remove();
            positions.delete(container);
        }
    }
    for (const sidebar of document.querySelectorAll(SIDEBAR)) {
        for (const button of sidebar.querySelectorAll(CATEGORY)) {
            // RovingFocusItem 使用实际 DOM 顺序；移动完整分类分支，使键盘和视觉顺序一致。
            let entry = button;
            while (entry.parentElement && entry.parentElement !== sidebar &&
                   !entry.parentElement.matches('[role="tree"], [role="group"]')) {
                entry = entry.parentElement;
            }
            const container = entry.parentElement;
            if (!container || container === sidebar || !sidebar.contains(container)) continue;
            const old = positions.get(container);
            if (old && old.entry !== entry) {
                old.marker.remove();
                positions.delete(container);
            }
            // 与 GuliNodes 的置顶扩展收敛到同一顺序；没有兄弟分类时独立置顶。
            const sibling = Array.from(container.children).find(child =>
                child !== entry && (child.matches(SIBLING) || child.querySelector(SIBLING)));
            const before = sibling ? sibling.nextElementSibling : container.firstElementChild;
            if (before === entry) continue;
            if (!positions.has(container)) {
                const marker = document.createComment("gg-poses-category-original-position");
                container.insertBefore(marker, entry);
                positions.set(container, { entry, marker });
            }
            container.insertBefore(entry, before);
        }
    }
}

function schedule() {
    if (enabled && !frame) frame = requestAnimationFrame(pinCategories);
}

function touchesSidebar(record) {
    if (record.target instanceof Element && record.target.closest(SIDEBAR)) return true;
    return [...record.addedNodes, ...record.removedNodes].some(node =>
        node instanceof Element && (node.matches(SIDEBAR) || node.querySelector(SIDEBAR)));
}

function setEnabled(value) {
    enabled = value !== false;
    if (!enabled) {
        observer?.disconnect();
        observer = null;
        if (frame) cancelAnimationFrame(frame);
        frame = 0;
        restorePositions();
        return;
    }
    if (!document.body) return;
    if (!observer) {
        observer = new MutationObserver(records => {
            if (records.some(touchesSidebar)) schedule();
        });
        observer.observe(document.body, { childList: true, subtree: true });
    }
    schedule();
}

app.registerExtension({
    name: "ComfyUI.GGPoses.NodeCategoryPriority",
    settings: [{
        id: SETTING,
        category: ["GuliPoses", "节点菜单"],
        name: "节点分类置顶",
        type: "boolean",
        defaultValue: true,
        tooltip: "在添加节点窗口中将 GuliPoses 分类紧接在 GuliNodes 后面；没有 GuliNodes 时排在分类首位。保留最相关入口和搜索相关性，关闭后立即恢复。",
        onChange: setEnabled,
    }],
    setup() {
        setEnabled(app.ui.settings.getSettingValue(SETTING, true));
    },
});
