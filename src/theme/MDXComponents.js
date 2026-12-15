// 本文（.md）から import なしで使える部品を登録する。
import MDXComponents from '@theme-original/MDXComponents';
import {SubmissionApp, SubmissionAppUrl, KintoneDomain, SlackWorkspace, Download} from '@site/src/components/SiteValue';

export default {
  ...MDXComponents,
  SubmissionApp,
  SubmissionAppUrl,
  KintoneDomain,
  SlackWorkspace,
  Download,
};
