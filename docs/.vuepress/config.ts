import { defineUserConfig } from 'vuepress'
import { viteBundler } from '@vuepress/bundler-vite'
import { defaultTheme } from '@vuepress/theme-default'
// import { plumeTheme } from 'vuepress-theme-plume'

export default defineUserConfig({
    // Site configuration
    locales: {
        '/': {
            lang: 'zh-CN',
            title: '鸣潮助手',
            description: '鸣潮助手使用文档',
        },
        '/en/': {
            lang: 'en-US',
            title: 'Wuthering Waves Assistant',
            description: 'Wuthering Waves Assistant Documentation',
        },
    },

    // Bundler configuration
    bundler: viteBundler(),

    // Theme configuration
    theme: defaultTheme({
        repo: 'wakening/WutheringWavesAssistant',

        locales: {
            '/': {
                selectLanguageName: '简体中文',
                navbar: [
                    { text: '首页', link: '/' },
                    { text: '命令行', link: '/CLI.html' },
                ],
            },

            '/en/': {
                selectLanguageName: 'English',
                navbar: [
                    { text: 'Home', link: '/en/' },
                    { text: 'CLI', link: '/en/CLI.html' },
                ],
            },
        },
    }),
})