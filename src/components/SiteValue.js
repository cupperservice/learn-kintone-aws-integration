// site.config.js の学校ごとの値を本文に表示する部品。
// src/theme/MDXComponents.js で登録しているので、各 .md から import せずに使える。
import React from 'react';
import useDocusaurusContext from '@docusaurus/useDocusaurusContext';
import useBaseUrl from '@docusaurus/useBaseUrl';

function useSiteValues() {
  return useDocusaurusContext().siteConfig.customFields ?? {};
}

/** 「課題提出アプリ」。URL が設定されていればリンクにする。 */
export function SubmissionApp({children = '課題提出アプリ'}) {
  const {submissionAppUrl} = useSiteValues();
  return submissionAppUrl ? <a href={submissionAppUrl}>{children}</a> : <>{children}</>;
}

/** 課題提出アプリの URL。未設定なら、教員から案内される旨を表示する。 */
export function SubmissionAppUrl() {
  const {submissionAppUrl} = useSiteValues();
  return submissionAppUrl ? (
    <a href={submissionAppUrl}>{submissionAppUrl}</a>
  ) : (
    <>URL は教員から案内されます</>
  );
}

/** 授業で使う kintone 環境のドメイン（例：example.cybozu.com）。 */
export function KintoneDomain() {
  const {kintoneSubdomain} = useSiteValues();
  return <code>{`${kintoneSubdomain || '<サブドメイン>'}.cybozu.com`}</code>;
}

/** 通知の演習で参加する Slack ワークスペース。 */
export function SlackWorkspace() {
  const {slackWorkspaceName, slackWorkspaceUrl} = useSiteValues();
  const name = slackWorkspaceName ? `Slack ワークスペース「${slackWorkspaceName}」` : '授業用の Slack ワークスペース';
  return slackWorkspaceUrl ? <a href={slackWorkspaceUrl}>{name}</a> : <>{name}</>;
}

/** static/ に置いたファイルのダウンロードリンク。href は static/ からのパスで書き、baseUrl は自動で付く。 */
export function Download({href, children}) {
  return (
    <a href={useBaseUrl(href)} download>
      {children}
    </a>
  );
}
