import { ComponentFixture, TestBed } from '@angular/core/testing';

import { EstateInfo } from './estate-info';

describe('EstateInfo', () => {
  let component: EstateInfo;
  let fixture: ComponentFixture<EstateInfo>;

  beforeEach(async () => {
    await TestBed.configureTestingModule({
      imports: [EstateInfo]
    })
    .compileComponents();

    fixture = TestBed.createComponent(EstateInfo);
    component = fixture.componentInstance;
    await fixture.whenStable();
  });

  it('should create', () => {
    expect(component).toBeTruthy();
  });
});
