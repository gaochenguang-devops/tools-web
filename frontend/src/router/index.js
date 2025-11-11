import { createRouter, createWebHistory } from 'vue-router';

// 直接使用异步导入定义异步组件
const NetworkCalc = () => import('../views/NetworkCalc.vue');
const SubnetDivision = () => import('../views/SubnetDivision.vue');
const IpSummary = () => import('../views/IpSummary.vue');
const IpTransform = () => import('../views/IpTransform.vue');
const IpLocation = () => import('../views/IpLocation.vue');
const DnsQuery = () => import('../views/DnsQuery.vue');
const LoanCalc = () => import('../views/LoanCalc.vue');
const NetworkTest = () => import('../views/NetworkTest.vue');
const EncodingTools = () => import('../views/EncodingTools.vue');
const IpContains = () => import('../views/IpContains.vue');
const AdminStats = () => import('../views/AdminStats.vue');
const NotFound = () => import('../views/NotFound.vue');

const routes = [
  { path: '/', redirect: '/network-calc' },
  { path: '/network-calc', name: 'NetworkCalc', component: NetworkCalc },
  { path: '/subnet-division', name: 'SubnetDivision', component: SubnetDivision },
  { path: '/ip-summary', name: 'IpSummary', component: IpSummary },
  { path: '/ip-transform', name: 'IpTransform', component: IpTransform },
  { path: '/ip-location', name: 'IpLocation', component: IpLocation },
  { path: '/dns-query', name: 'DnsQuery', component: DnsQuery },
  { path: '/loan-calc', name: 'LoanCalc', component: LoanCalc },
  { path: '/network-test', name: 'NetworkTest', component: NetworkTest },
  { path: '/encoding-tools', name: 'EncodingTools', component: EncodingTools },
  { path: '/ip-contains', name: 'IpContains', component: IpContains },
  // 隐藏的管理后台路由（需要密码访问）
  { path: '/admin-stats-dashboard', name: 'AdminStats', component: AdminStats, meta: { hidden: true } },
  // 404 页面 - 必须放在最后
  { path: '/:pathMatch(.*)*', name: 'NotFound', component: NotFound }
];

const router = createRouter({
  history: createWebHistory(),
  routes
});

export default router;
