// @ts-check
import {themes as prismThemes} from 'prism-react-renderer';
import site from './site.config.js';

/** @type {import('@docusaurus/types').Config} */
const config = {
  title: site.title,
  tagline: site.tagline,
  favicon: 'img/favicon.ico',

  future: {
    v4: true,
  },

  url: site.url,
  baseUrl: site.baseUrl,

  organizationName: site.organizationName,
  projectName: site.projectName,

  // 本文の <SubmissionApp /> などが参照する学校ごとの値（src/components/SiteValue.js）
  customFields: {
    submissionAppUrl: site.submissionAppUrl,
    kintoneSubdomain: site.kintoneSubdomain,
    slackWorkspaceName: site.slackWorkspaceName,
    slackWorkspaceUrl: site.slackWorkspaceUrl,
  },

  onBrokenLinks: 'throw',

  i18n: {
    defaultLocale: 'ja',
    locales: ['ja'],
  },

  presets: [
    [
      'classic',
      /** @type {import('@docusaurus/preset-classic').Options} */
      ({
        docs: {
          sidebarPath: './sidebars.js',
          routeBasePath: '/',
        },
        blog: false,
        theme: {
          customCss: './src/css/custom.css',
        },
      }),
    ],
  ],

  themeConfig:
    /** @type {import('@docusaurus/preset-classic').ThemeConfig} */
    ({
      colorMode: {
        respectPrefersColorScheme: true,
      },
      navbar: {
        title: site.navbarTitle,
        items: [
          {
            type: 'docSidebar',
            sidebarId: 'tutorialSidebar',
            position: 'left',
            label: 'ドキュメント',
          },
        ],
      },
      footer: {
        style: 'dark',
        copyright: `本文は <a href="https://creativecommons.org/licenses/by/4.0/deed.ja">CC BY 4.0</a>、サンプルコードは MIT ライセンスで提供しています。Built with Docusaurus.`,
      },
      prism: {
        theme: prismThemes.github,
        darkTheme: prismThemes.dracula,
      },
    }),
};

export default config;
