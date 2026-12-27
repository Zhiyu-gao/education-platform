import js from "@eslint/js";
import globals from "globals";
import vue from "eslint-plugin-vue";

export default [
  { ignores: ["dist", "node_modules", "html", "**/._*"] },
  js.configs.recommended,
  ...vue.configs["flat/essential"],
  {
    files: ["**/*.{js,vue}"],
    languageOptions: {
      ecmaVersion: "latest",
      sourceType: "module",
      globals: {
        ...globals.browser,
        ...globals.node,
        ref: "readonly", computed: "readonly", reactive: "readonly", readonly: "readonly",
        watch: "readonly", watchEffect: "readonly", toRef: "readonly", toRefs: "readonly",
        nextTick: "readonly", onMounted: "readonly", onUnmounted: "readonly",
        onActivated: "readonly", onDeactivated: "readonly", onBeforeUnmount: "readonly", provide: "readonly", inject: "readonly",
        getCurrentInstance: "readonly", resolveComponent: "readonly", defineComponent: "readonly",
        h: "readonly", useRoute: "readonly", useRouter: "readonly", useStore: "readonly"
      },
    },
    rules: {
      "no-unused-vars": ["error", { "args": "none", "caughtErrors": "none", "ignoreRestSiblings": true }],
      "no-useless-escape": "off",
      "vue/no-unused-vars": "off",
      "vue/multi-word-component-names": "off",
      "vue/no-mutating-props": "off"
    }
  }
];
