<!-- CODENOW:01:START -->
【产品名称】Demo Fixture
<!-- CODENOW:01:END -->

<!-- CODENOW:02:START -->
【页面与路由】
- `page-index`：`demo/index.html` → `/`
- `page-details`：`demo/details.html` → `/details`

【API 字段映射】
| 页面 / Mock | UI 字段 | Demo mock 字段 | API 字段 | 转换规则 | API 缺失时的可见行为 |
| --- | --- | --- | --- | --- | --- |
| users.json | 用户编号 | id | user.id | 原样 | 显示未知编号 |
| users.json | 用户邮箱 | email | user.email | 小写 | 显示未提供 |
| admins.json | 管理员编号 | id | admin.id | 原样 | 显示未知编号 |
| admins.json | 管理员角色 | role | admin.role | 原样 | 显示未配置 |
<!-- CODENOW:02:END -->
