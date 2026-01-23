import { ComponentFixture, TestBed } from '@angular/core/testing';

import { TaxInfo } from './tax-info';

describe('TaxInfo', () => {
  let component: TaxInfo;
  let fixture: ComponentFixture<TaxInfo>;

  beforeEach(async () => {
    await TestBed.configureTestingModule({
      imports: [TaxInfo]
    })
    .compileComponents();

    fixture = TestBed.createComponent(TaxInfo);
    component = fixture.componentInstance;
    await fixture.whenStable();
  });

  it('should create', () => {
    expect(component).toBeTruthy();
  });
});
