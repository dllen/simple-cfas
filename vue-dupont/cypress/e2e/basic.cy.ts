describe('杜邦分析页面', () => {
  it('加载并计算', () => {
    cy.visit('/')
    cy.contains('仪表盘')
    cy.contains('杜邦分析').click()
    cy.get('input').first().type('50000')
    cy.contains('计算').click()
    cy.contains('ROE')
  })
})