export default {
	baseUrl: 'http://localhost:8080/cloudranking/',
	name: '/cloudranking',
	indexNav: [
		{
			name: '网易云排行耪',
			url: '/index/songinfo',
		},
		{
			name: '公告信息',
			url: '/index/news'
		},
	],
	cateList: [
		{
			name: '公告信息',
			refTable: 'newstype',
			refColumn: 'typename',
		},
	]
}
