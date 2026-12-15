// @ts-check
// 学校ごとに変える値は、このファイルだけにまとめています。
// 自校用のサイトを公開するときは、リポジトリを fork してこのファイルを書き換えてください。
// 空文字のままの項目は、どの学校でも通じる一般的な文言で表示されます。
// 詳しくは docs/teacher-guide.md（教員向け導入ガイド）を参照してください。

const siteConfig = {
  // サイト名・キャッチコピー（ナビバー・タブ・フッターに表示）
  title: 'kintone と AWS で学ぶ業務アプリ開発演習',
  navbarTitle: 'kintone 演習',
  tagline: 'kintone と AWS を使った業務アプリ開発演習',

  // 公開先（GitHub Pages の場合は https://<ユーザー名>.github.io と /<リポジトリ名>/）
  url: 'https://cupperservice.github.io',
  baseUrl: '/learn-kintone-aws-integration/',
  organizationName: 'cupperservice',
  projectName: 'learn-kintone-aws-integration',

  // 課題提出アプリの URL（例：https://example.cybozu.com/k/7/）
  // 空のときは「教員が指定する課題提出アプリ」と表示する
  submissionAppUrl: '',

  // 授業で使う kintone 環境のサブドメイン（例：example → example.cybozu.com）
  // 空のときは「<サブドメイン>.cybozu.com」と表示する
  kintoneSubdomain: '',

  // 通知の演習で参加する Slack ワークスペースの名前と URL
  // 空のときは「授業用の Slack ワークスペース」と表示する
  slackWorkspaceName: '',
  slackWorkspaceUrl: '',
};

export default siteConfig;
